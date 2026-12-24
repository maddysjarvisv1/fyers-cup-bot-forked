"""Regression tests for the bugs that orphaned a live SONACOMS position.

Live incident 2026-11-10: SONACOMS-EQ 16 @873.5 was booked in the ledger as SOLD at
821.1 (reason STOP_EXIT, -838.40) while the shares were never sold and the protective
GTT was still resting at Fyers. The bot then skipped the position every day as "not
opened by this bot", so breakeven (+10%) and trailing never ran and the stop stayed at
its original 821.1.

Three independent defects combined to cause it:

  1. LiveBroker.positions() swallowed a failed holdings() read as "no holdings". CNC
     delivery positions live in the holdings book, so every delivery position silently
     vanished from the snapshot — the "positions 15 -> positions 2" flicker seen live.
     The bot read that empty list as an exit.

  2. bot.cycle() wiped every `sell_stop_id` on the first cycle of a new day. Correct for
     a DAY stop (it dies with the session), wrong for a GTT (it rests until cancelled or
     filled). The bot therefore forgot a live stop id.

  3. With no stop id to cancel, the gone-position guard in _reconcile_live could not
     fire, so the flickering read was taken as proof of an exit and a synthetic
     STOP_EXIT was written at the stop price.

These tests fail on the pre-fix code and pass after it.
"""
import pytest

from bot import CupBot
from conftest import WL


def _bot(double, tmp_path, price_map, watchlist=None):
    return CupBot(double,
                  lambda syms: {s: price_map[s] for s in syms if s in price_map},
                  watchlist if watchlist is not None else WL,
                  state_path=str(tmp_path / "st.json"),
                  mode="LIVE", alerts=False, verbose=False)


# ---------------------------------------------------------------------------
# Defect 1 — the root cause: a failed holdings() read silently dropped every
# CNC delivery position from the snapshot.
# ---------------------------------------------------------------------------
class _StubClient:
    """Minimal Fyers client exposing only the two books positions() reads."""

    def __init__(self, holdings_ok=True):
        self.holdings_ok = holdings_ok

    def positions(self):
        return {"s": "ok", "netPositions": []}

    def holdings(self):
        if not self.holdings_ok:
            raise RuntimeError("holdings timed out")
        return {"s": "ok", "holdings": [{"symbol": "NSE:SONACOMS-EQ", "quantity": 16,
                              "costPrice": 873.5}]}


def test_failed_holdings_read_raises_instead_of_dropping_delivery_positions(tmp_path):
    from broker import LiveBroker

    ok = LiveBroker(_StubClient(holdings_ok=True), state_path=str(tmp_path / "a.json"))
    syms = [p["symbol"] for p in ok.positions()]
    assert any("SONACOMS" in s for s in syms), (
        "a CNC delivery position must appear in the merged snapshot")

    bad = LiveBroker(_StubClient(holdings_ok=False), state_path=str(tmp_path / "b.json"))
    with pytest.raises(Exception):
        bad.positions()
    # The point: it must RAISE, not return [] — an empty list is indistinguishable
    # from "you hold nothing" and is what the bot acted on.


# ---------------------------------------------------------------------------
# Defect 2 — a GTT stop id must survive the daily rollover.
# ---------------------------------------------------------------------------
def test_gtt_stop_id_survives_the_day_rollover(double, tmp_path):
    double.positions_map["WINNER"] = {"qty": 100, "avg": 100.0}
    bot = _bot(double, tmp_path, {"WINNER": 100.0})
    bot.cycle()

    ps = bot.pos_state["WINNER"]
    assert ps["sell_stop_id"], "the protective stop id must be recorded"
    assert ps["stop_kind"] == "gtt"

    # Simulate the first cycle of the next session.
    bot._last_clock_day = "1970-01-01"
    bot.cycle()

    ps = bot.pos_state["WINNER"]
    assert ps["sell_stop_id"], (
        "a GTT survives the daily close, so its id must survive the day rollover too — "
        "wiping it is what let the bot forget a live stop")
    assert ps["stop_kind"] == "gtt"


# ---------------------------------------------------------------------------
# Defect 3 — no stop id on record + a live GTT covering the position must NOT
# be read as an exit.
# ---------------------------------------------------------------------------
def test_position_with_live_gtt_is_not_booked_as_exited(double, tmp_path):
    double.positions_map["WINNER"] = {"qty": 100, "avg": 100.0}
    bot = _bot(double, tmp_path, {"WINNER": 100.0})
    bot.cycle()
    sid = bot.pos_state["WINNER"]["sell_stop_id"]
    assert sid

    # Reproduce the 2026-11-10 shape: the id is lost, and the position is missing
    # from the snapshot for long enough to look like an exit.
    bot.pos_state["WINNER"]["sell_stop_id"] = None
    double.positions_map.clear()
    for _ in range(bot.gone_confirm_cycles + 1):
        bot.cycle()

    assert "WINNER" in bot.pos_state, (
        "a live GTT still covers the position — booking a synthetic exit orphans it "
        "and silently disables breakeven and trailing")
    assert bot.pos_state["WINNER"]["sell_stop_id"] == sid, (
        "the live GTT must be re-adopted as the stop")


def test_position_with_no_gtt_and_no_stop_id_is_still_cleaned_up(double, tmp_path):
    """The guard must not keep a position that genuinely has no stop anywhere."""
    double.positions_map["WINNER"] = {"qty": 100, "avg": 100.0}
    bot = _bot(double, tmp_path, {"WINNER": 100.0})
    bot.cycle()

    # Cancel the stop at the broker AND lose the id: nothing covers the position.
    for o in list(double.pending):
        double.cancel(o["id"])
    bot.pos_state["WINNER"]["sell_stop_id"] = None
    double.positions_map.clear()
    for _ in range(bot.gone_confirm_cycles + 1):
        bot.cycle()

    assert "WINNER" not in bot.pos_state, (
        "with no live stop and no shares, the position must still be cleaned up")


# ---------------------------------------------------------------------------
# Defect 4 — a GTT id is rejected on the plain order endpoints (code=-51
# "invalid order id"), so modify/cancel must route to the GTT endpoints.
# Without this, breakeven and trailing silently failed on every GTT stop.
# ---------------------------------------------------------------------------
def test_gtt_stop_is_modified_and_cancelled_through_the_gtt_endpoints(tmp_path):
    from broker import LiveBroker

    class _Client:
        def __init__(self):
            self.calls = []

        def place_sell_gtt(self, symbol, qty, trigger, order_tag="cupbot"):
            self.calls.append(("place_sell_gtt", symbol, qty, trigger))
            return {"s": "ok", "id": "GTT1"}

        def modify_gtt(self, oid, trigger, limit=None, qty=None):
            self.calls.append(("modify_gtt", oid, trigger))
            return {"s": "ok"}

        def modify_order(self, oid, **k):
            self.calls.append(("modify_order", oid))
            return {"s": "ok"}

        def cancel_gtt(self, oid):
            self.calls.append(("cancel_gtt", oid))
            return {"s": "ok"}

        def cancel_order(self, oid):
            self.calls.append(("cancel_order", oid))
            return {"s": "ok"}

    c = _Client()
    b = LiveBroker(c, state_path=str(tmp_path / "s.json"))
    oid = b.place_sell_stop_gtt("NSE:SONACOMS-EQ", 16, 821.1)
    b.modify_stop(oid, 873.5)
    b.cancel(oid)

    kinds = [x[0] for x in c.calls]
    assert "modify_gtt" in kinds, "a GTT stop must be moved via the GTT endpoint"
    assert "modify_order" not in kinds, "a GTT id is invalid on the order endpoint"
    assert "cancel_gtt" in kinds, "a GTT stop must be cancelled via the GTT endpoint"
    assert "cancel_order" not in kinds
