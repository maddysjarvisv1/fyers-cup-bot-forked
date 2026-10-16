"""
Regression tests for the Fyers v3 Order Layer contract and GTT protective stops.

Every test here targets a specific production bug or contract gap discovered
empirically against the live Fyers v3 API, and would have FAILED before the fix:

  1. GTT orderInfo.leg1.price schema & tick alignment:
     - Catches original bug: FyersClient.place_buy_gtt sent price=0, which Fyers
       rejected with code=-50 "orderInfo.leg1.price: Must be greater than or equal to 0.0025".
  2. Never-silent failure & no GTT->DAY downgrade:
     - Catches original bug: place_buy_gtt defaulted to validity="DAY" and returned
       the raw Fyers response dict without _ok() validation or alerting; /orders/sync
       accepted validity="GTT" locally even though Fyers rejects it with code=-50.
  3. LiveBroker GTT protective stop lifecycle & gtt_orderbook field names:
     - Catches original bug: LiveBroker only read /orders (status, side, stopPrice,
       orderTag) and never /gtt/orders (ord_status, tran_side, price_trigger, ordertag),
       and CupBot cleared sell_stop_id on day-roll even when a GTT stop survived overnight.
  4. Zero naked window on stop replacement + rollback on unconfirmed cancel:
     - Catches original bug: LiveBroker.modify_stop_qty cancelled the old stop BEFORE
       placing the replacement (leaving 0 active stops in between, or permanently naked
       if the replacement failed), and modify_stop had no replacement path when PATCH
       /orders/sync rejected a GTT order id with code=-51.
  5. Market Price Protection (type=4) fill recognition & status=5 orderbook rejection alert:
     - Catches original bug: LiveBroker.feed() checked `otype != 3` (ignoring Fyers's
       MPP-converted type=4 stop fills) and silently ignored status=5 (Rejected) rows.
"""
from __future__ import annotations

import json
import os
import sys
from unittest.mock import MagicMock

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from bot import CupBot
from broker import LiveBroker, PaperBroker
from fyers_client import FyersClient, FyersError


def _mock_client() -> FyersClient:
    c = FyersClient.__new__(FyersClient)
    c.app_id = "TEST"
    c.warnings = []
    c.fy = MagicMock()
    c.fy.place_order.return_value = {"s": "ok", "code": 1101, "id": "ORD-101"}
    c.fy.place_gtt_order.return_value = {"s": "ok", "code": 1101, "id": "GTT-101"}
    c.fy.modify_order.return_value = {"s": "ok", "code": 1102, "id": "ORD-101"}
    c.fy.modify_gtt_order.return_value = {"s": "ok", "code": 1102, "id": "GTT-101"}
    c.fy.cancel_order.return_value = {"s": "ok", "code": 1103, "id": "ORD-101"}
    c.fy.cancel_gtt_order.return_value = {"s": "ok", "code": 1103, "id": "GTT-101"}
    c.fy.orderbook.return_value = {"s": "ok", "orderBook": []}
    c.fy.gtt_orderbook.return_value = {"s": "ok", "orderBook": []}
    c.fy.positions.return_value = {"s": "ok", "netPositions": []}
    return c


# ===========================================================================
# 1. GTT leg1.price >= 0.0025 and tick-aligned (catches original price=0 bug)
# ===========================================================================
def test_gtt_payload_sets_positive_tick_aligned_leg1_price_and_rejects_zero():
    """Original bug caught by:
      - `assert buy_payload["orderInfo"]["leg1"]["price"] == 436.30` (was 0)
      - `assert sell_payload["orderInfo"]["leg1"]["price"] == 410.10`
      - `pytest.raises(FyersError, match=r"orderInfo\\.leg1\\.price.*0\\.0025")` on price=0
    """
    c = _mock_client()

    buy_resp = c.place_buy_gtt("NAZARA", 28, 436.30, order_tag="cupbot")
    assert buy_resp["s"] == "ok"
    buy_payload = c.fy.place_gtt_order.call_args[0][0]
    assert buy_payload["symbol"] == "NSE:NAZARA-EQ"
    assert buy_payload["side"] == 1
    assert buy_payload["productType"] == "CNC"
    assert buy_payload["orderInfo"]["leg1"]["price"] >= 0.0025
    assert buy_payload["orderInfo"]["leg1"]["price"] == 436.30
    assert buy_payload["orderInfo"]["leg1"]["triggerPrice"] == 436.30
    assert buy_payload["orderInfo"]["leg1"]["qty"] == 28

    sell_resp = c.place_sell_gtt("NAZARA", 28, 410.10, order_tag="cupbot")
    assert sell_resp["s"] == "ok"
    sell_payload = c.fy.place_gtt_order.call_args[0][0]
    assert sell_payload["side"] == -1
    assert sell_payload["orderInfo"]["leg1"]["price"] == 410.10
    assert sell_payload["orderInfo"]["leg1"]["triggerPrice"] == 410.10
    assert sell_payload["orderInfo"]["leg1"]["qty"] == 28

    mod_resp = c.modify_gtt_order("GTT-101", 420.05, 14)
    assert mod_resp["s"] == "ok"
    mod_payload = c.fy.modify_gtt_order.call_args[0][0]
    assert mod_payload == {
        "id": "GTT-101",
        "orderInfo": {
            "leg1": {
                "price": 420.05,
                "triggerPrice": 420.05,
                "qty": 14,
            }
        },
    }

    # Explicit price=0 or unaligned price must be blocked pre-flight before HTTP
    c.fy.place_gtt_order.reset_mock()
    with pytest.raises(FyersError, match=r"orderInfo\.leg1\.price.*0\.0025"):
        c.place_buy_gtt("NAZARA", 28, 436.30, price=0)
    with pytest.raises(FyersError, match=r"orderInfo\.leg1\.price.*0\.0025"):
        c.place_sell_gtt("NAZARA", 28, 410.10, price=0)
    with pytest.raises(FyersError, match=r"tick_size:.*436\.28"):
        c.place_buy_gtt("NAZARA", 28, 436.30, price=436.28)
    assert c.fy.place_gtt_order.call_count == 0


# ===========================================================================
# 2. Failure is never silent: broker rejection raises + alerts; no DAY fallback
# ===========================================================================
def test_gtt_rejection_and_invalid_validity_raise_and_alert_never_fallback_to_day(alert_log):
    """Original bug caught by:
      - `pytest.raises(FyersError, match=r"code=-50.*Must be greater than or equal to 0.0025")`
        when fy.place_gtt_order returns s="error" (previously returned raw error dict)
      - `pytest.raises(FyersError, match=r"validity")` when validity="DAY" is passed to GTT
      - `pytest.raises(FyersError, match=r"/orders/sync does not accept validity='GTT'")`
        when validity="GTT" is passed to place_buy_stop / place_sell_stop / modify_order
    """
    c = _mock_client()
    c.fy.place_gtt_order.return_value = {
        "s": "error",
        "code": -50,
        "message": "orderInfo.leg1.price: Must be greater than or equal to 0.0025",
    }

    with pytest.raises(FyersError, match=r"code=-50.*Must be greater than or equal to 0\.0025"):
        c.place_buy_gtt("NAZARA", 28, 436.30)
    assert any("code=-50" in a[2] for a in alert_log["error"])

    with pytest.raises(FyersError, match=r"code=-50.*Must be greater than or equal to 0\.0025"):
        c.place_sell_gtt("NAZARA", 28, 410.10)
    assert c.fy.place_order.call_count == 0, "GTT failure must NEVER fall back to DAY place_order"

    # Non-GTT validity on GTT methods must raise FyersError before HTTP
    c.fy.place_gtt_order.reset_mock()
    with pytest.raises(FyersError, match=r"validity"):
        c.place_buy_gtt("NAZARA", 28, 436.30, validity="DAY")
    with pytest.raises(FyersError, match=r"validity"):
        c.place_sell_gtt("NAZARA", 28, 410.10, validity="DAY")
    with pytest.raises(FyersError, match=r"validity"):
        c.modify_gtt_order("GTT-101", 410.10, 28, validity="DAY")
    assert c.fy.place_gtt_order.call_count == 0

    # Passing validity="GTT" to /orders/sync methods must raise FyersError
    with pytest.raises(FyersError, match=r"/orders/sync does not accept validity='GTT'"):
        c.place_buy_stop("NAZARA", 28, 436.30, validity="GTT")
    with pytest.raises(FyersError, match=r"/orders/sync does not accept validity='GTT'"):
        c.place_sell_stop("NAZARA", 28, 410.10, validity="GTT")
    with pytest.raises(FyersError, match=r"/orders/sync does not accept validity='GTT'"):
        c.modify_order("ORD-101", stop_price=410.10, validity="GTT")
    assert c.fy.place_order.call_count == 0


# ===========================================================================
# 3. LiveBroker GTT protective stop & real gtt_orderbook schema parsing
# ===========================================================================
def test_live_broker_gtt_protective_stop_and_gtt_orderbook_schema_and_day_roll(tmp_path):
    """Original bug caught by:
      - `assert lb.open_orders("ITC")[0]["id"] == "26101600001240"` when the stop
        is in `gtt_orderbook()` with Fyers's real keys (`ord_status`, `tran_side`,
        `price_trigger`, `price_limit`, `ordertag`) and `orderbook()` is empty.
      - `assert bot2.pos_state["ITC"]["sell_stop_id"] == "26101600001240"` after
        day-roll when the GTT stop is still resting at the broker.
    """
    c = _mock_client()
    c.fy.place_gtt_order.return_value = {
        "s": "ok",
        "code": 1101,
        "id": "26101600001240",
        "message": "Successfully placed order",
    }
    c.fy.gtt_orderbook.return_value = {
        "s": "ok",
        "code": 200,
        "orderBook": [
            {
                "id": "26101600001240",
                "symbol": "NSE:ITC-EQ",
                "ord_status": 6,
                "tran_side": -1,
                "price_trigger": 240.0,
                "price_limit": 240.0,
                "qty": 10,
                "ordertag": "1:GTTcup",
                "report_type": "NEW",
            }
        ],
    }
    c.fy.positions.return_value = {
        "s": "ok",
        "netPositions": [{"symbol": "NSE:ITC-EQ", "netQty": 10, "avgPrice": 255.0}],
    }

    lb_state = tmp_path / "live_state.json"
    lb = LiveBroker(c, tag="cup", state_path=str(lb_state))
    assert lb.use_gtt is True

    sid = lb.place_sell_stop("ITC", 10, 240.0, order_tag="cup")
    assert sid == "26101600001240"
    assert c.fy.place_gtt_order.call_count == 1
    assert c.fy.place_order.call_count == 0

    oo = lb.open_orders("ITC", mine_only=True)
    assert len(oo) == 1
    assert oo[0]["id"] == "26101600001240"
    assert oo[0]["side"] == "SELL"
    assert oo[0]["trigger"] == 240.0
    assert oo[0]["qty"] == 10
    assert oo[0]["validity"] == "GTT"
    assert oo[0]["mine"] is True

    # Simulate day roll on CupBot: GTT stop is still resting in gtt_orderbook,
    # so CupBot must keep sell_stop_id rather than wiping it and stacking a duplicate.
    bot_state = tmp_path / "bot_state.json"
    bot_state.write_text(
        json.dumps(
            {
                "_day": "2000-01-01",
                "ITC": {
                    "state": {
                        "entry": 255.0,
                        "qty_total": 10,
                        "qty_remaining": 10,
                        "phase": "ACTIVE",
                        "sl": 240.0,
                        "highest": 255.0,
                    },
                    "sell_stop_id": "26101600001240",
                },
            }
        ),
        encoding="utf-8",
    )
    wl = [{"symbol": "ITC", "rim": 245.0, "trigger": 254.80, "qty": 10}]
    bot2 = CupBot(lb, lambda _s: {"ITC": 256.0}, wl, state_path=str(bot_state), mode="LIVE", verbose=False)
    assert bot2.pos_state["ITC"]["sell_stop_id"] == "26101600001240"
    c.fy.place_gtt_order.reset_mock()
    bot2.cycle()
    assert c.fy.place_gtt_order.call_count == 0, "must not place a duplicate GTT stop after day roll"


# ===========================================================================
# 4. No naked window on stop replacement + rollback on unconfirmed cancel
# ===========================================================================
class StatefulGttOrderStore:
    """Stateful GTT order store that records active SELL stop IDs after every
    broker call so tests can prove there is NEVER an instant with 0 active stops."""

    def __init__(self, *, reject_modify=True, fail_new_place=False, fail_cancel_id=None):
        self.reject_modify = reject_modify
        self.fail_new_place = fail_new_place
        self.fail_cancel_id = fail_cancel_id
        self.orders: dict[str, dict] = {}
        self.timeline: list[tuple[str, list[str]]] = []
        self._seq = 0

    def _active_sell_ids(self) -> list[str]:
        return [
            oid for oid, o in self.orders.items()
            if o["ord_status"] == 6 and o["tran_side"] == -1
        ]

    def _snap(self, op: str) -> None:
        self.timeline.append((op, self._active_sell_ids()))

    def place_sell_gtt(self, symbol, qty, trigger, price=None, order_tag="cupbot", **_kw):
        if self.fail_new_place and len(self.orders) >= 1:
            self._snap("place_sell_gtt_failed")
            raise FyersError("sell-gtt failed: code=-50 msg=Simulated placement failure")
        self._seq += 1
        oid = f"GTT{self._seq:04d}"
        self.orders[oid] = {
            "id": oid,
            "symbol": f"NSE:{symbol}-EQ",
            "ord_status": 6,
            "tran_side": -1,
            "price_trigger": trigger,
            "price_limit": price if price is not None else trigger,
            "qty": int(qty),
            "ordertag": f"1:GTT{order_tag}",
        }
        self._snap(f"place_sell_gtt:{oid}")
        return {"s": "ok", "code": 1101, "id": oid}

    def modify_gtt_order(self, order_id, trigger, qty, **_kw):
        if self.reject_modify:
            self._snap(f"modify_gtt_rejected:{order_id}")
            raise FyersError(f"modify-gtt {order_id} failed: code=-51 msg=invalid order id")
        o = self.orders[order_id]
        o["price_trigger"] = trigger
        o["price_limit"] = trigger
        o["qty"] = int(qty)
        self._snap(f"modify_gtt_ok:{order_id}")
        return {"s": "ok", "code": 1102, "id": order_id}

    def cancel_gtt_order(self, order_id):
        oid = str(order_id)
        if self.fail_cancel_id == oid:
            self._snap(f"cancel_gtt_failed:{oid}")
            return {"s": "error", "code": -50, "message": "gateway timeout during cancel"}
        if oid in self.orders:
            self.orders[oid]["ord_status"] = 1
        self._snap(f"cancel_gtt_ok:{oid}")
        return {"s": "ok", "code": 1103, "id": oid}

    def gtt_orderbook(self):
        return {"s": "ok", "orderBook": list(self.orders.values())}

    def orderbook(self):
        return {"s": "ok", "orderBook": []}

    def positions(self):
        return {"s": "ok", "netPositions": []}


def test_replace_stop_has_zero_naked_window_and_rolls_back_on_cancel_failure(tmp_path):
    """Original bug caught by:
      - `assert all(len(active_ids) >= 1 for _, active_ids in store.timeline)`
        (previously `modify_stop_qty` cancelled old_id BEFORE placing new_id,
        producing `active_ids == []` after cancel and leaving the position naked).
      - Rollback assertion when old cancel fails: new_id is cancelled and old_id remains active.
    """
    # Case A: Happy-path replacement when in-place modify is rejected
    store = StatefulGttOrderStore(reject_modify=True)
    lb = LiveBroker(store, tag="cup", state_path=str(tmp_path / "live_a.json"))
    old_id = lb.place_sell_stop("ITC", 10, 240.0, order_tag="cup")
    store.timeline.clear()

    res = lb.modify_stop_qty(old_id, 5, 245.05, symbol="ITC", order_tag="cup")
    new_id = res["id"]
    assert new_id == "GTT0002"
    assert all(len(active_ids) >= 1 for _, active_ids in store.timeline), (
        f"Naked window detected in timeline: {store.timeline}"
    )
    # Overlap step had BOTH stops active before old_id was cancelled
    assert any(set(active_ids) == {"GTT0001", "GTT0002"} for _, active_ids in store.timeline)
    assert store.timeline[-1][1] == ["GTT0002"]

    # Case B: Replacement placement fails -> old stop was never cancelled (still active)
    store_b = StatefulGttOrderStore(reject_modify=True, fail_new_place=True)
    lb_b = LiveBroker(store_b, tag="cup", state_path=str(tmp_path / "live_b.json"))
    old_b = lb_b.place_sell_stop("ITC", 10, 240.0, order_tag="cup")
    store_b.timeline.clear()

    with pytest.raises(FyersError, match="Simulated placement failure"):
        lb_b.modify_stop_qty(old_b, 5, 245.05, symbol="ITC", order_tag="cup")
    assert all(active_ids == ["GTT0001"] for _, active_ids in store_b.timeline)

    # Case C: Old stop cancel fails -> replacement is rolled back, old stop stays active, raises
    store_c = StatefulGttOrderStore(reject_modify=True, fail_cancel_id="GTT0001")
    lb_c = LiveBroker(store_c, tag="cup", state_path=str(tmp_path / "live_c.json"))
    old_c = lb_c.place_sell_stop("ITC", 10, 240.0, order_tag="cup")
    store_c.timeline.clear()

    with pytest.raises(RuntimeError, match="rolled back replacement GTT0002"):
        lb_c.modify_stop(old_c, 245.05, symbol="ITC", qty=10, order_tag="cup")
    assert all(len(active_ids) >= 1 for _, active_ids in store_c.timeline)
    assert store_c.timeline[-1][1] == ["GTT0001"]


# ===========================================================================
# 5. MPP type=4 stop fill recognition & status=5 orderbook rejection alerting
# ===========================================================================
def test_live_broker_feed_recognizes_mpp_type4_stop_fills_and_alerts_status5_rejections(alert_log, tmp_path):
    """Original bug caught by:
      - `assert len(fills) == 1 and fills[0]["reason"] == "ENTRY"` on a filled
        type=4 (SL-L with MPP limitPrice=442.8, stopPrice=436.3) orderbook row
        (previously skipped because `otype != 3`).
      - `assert len(lb.rejected_orders) == 1` and `assert any("status=5" in a[2] ...)`
        when an order lands in `/orders` with `status=5` (Rejected).
    """
    c = _mock_client()
    c.fy.orderbook.return_value = {
        "s": "ok",
        "orderBook": [
            # Filled BUY stop that Fyers converted from type=3 SL-M to type=4 SL-L with MPP
            {
                "id": "26101600212902",
                "symbol": "NSE:NAZARA-EQ",
                "status": 2,
                "type": 4,
                "side": 1,
                "qty": 28,
                "filledQty": 28,
                "stopPrice": 436.3,
                "limitPrice": 442.8,
                "tradedPrice": 436.5,
                "orderTag": "1:cup",
            },
            # Filled partial-book Market SELL that Fyers converted from type=2 to type=1 (stopPrice=0)
            {
                "id": "26101600212999",
                "symbol": "NSE:NAZARA-EQ",
                "status": 2,
                "type": 1,
                "side": -1,
                "qty": 14,
                "filledQty": 14,
                "stopPrice": 0,
                "limitPrice": 515.0,
                "tradedPrice": 523.6,
                "orderTag": "1:cup",
            },
            # Gateway-accepted order that RMS rejected in the orderbook (status=5)
            {
                "id": "26101600349513",
                "symbol": "NSE:ITC-EQ",
                "status": 5,
                "type": 4,
                "side": -1,
                "qty": 1,
                "stopPrice": 240.0,
                "limitPrice": 237.55,
                "message": "RED:RULE:{Check Holdings Including BTST except t2t}No Holdings uploaded",
                "orderTag": "1:cup",
            },
        ],
    }

    lb = LiveBroker(c, tag="cup", state_path=str(tmp_path / "live_feed.json"))
    fills = lb.feed()

    assert len(fills) == 1
    assert fills[0] == {
        "symbol": "NAZARA",
        "side": "BUY",
        "qty": 28,
        "price": 436.5,
        "reason": "ENTRY",
    }
    assert len(lb.rejected_orders) == 1
    assert lb.rejected_orders[0]["id"] == "26101600349513"
    assert "RED:RULE" in lb.rejected_orders[0]["message"]
    assert any("status=5" in a[2] and "RED:RULE" in a[2] for a in alert_log["error"])
