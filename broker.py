"""
Broker layer with identical interface for PAPER and LIVE.

PaperBroker  — simulates fills against a price feed (live Fyers quotes OR a
               scripted path), tracks orders/positions/trades/P&L in JSON.
LiveBroker   — same methods, routed to real Fyers via FyersClient.

The strategy code (bot.py) is written against this interface, so flipping
paper -> live is a one-line change. NOTHING here places a real order unless
you construct a LiveBroker.

Order model (both): buy-stop and sell-stop are SL-M orders that rest until the
trigger is crossed, then fill at market. Sell-stops are used as the trailing
stop-loss (trigger modified as the SL moves up).
"""
import os
import json
import time
from datetime import datetime, timezone, timedelta
from decimal import Decimal, ROUND_HALF_UP

IST = timezone(timedelta(hours=5, minutes=30))   # India has no DST

_DEFAULT_TICK_SIZE = 0.05
TICK_SIZE = float(os.getenv("TICK_SIZE", str(_DEFAULT_TICK_SIZE)))


def align_tick(price: float, tick: float | None = None) -> float:
    """Round ``price`` to the nearest valid exchange tick (default NSE equity 0.05).

    Overridable via explicit ``tick`` argument, ``broker.TICK_SIZE`` module
    constant, or the ``TICK_SIZE`` environment variable.
    """
    if tick is None:
        if TICK_SIZE != _DEFAULT_TICK_SIZE:
            tick = TICK_SIZE
        else:
            env_tick = os.getenv("TICK_SIZE")
            tick = float(env_tick) if env_tick else TICK_SIZE
    t = Decimal(str(tick))
    if t <= 0:
        return float(price)
    d = Decimal(str(float(price)))
    steps = (d / t).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return float(steps * t)


align_to_tick = align_tick
round_to_tick = align_tick


def _now():
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")


def _today():
    return datetime.now(IST).strftime("%Y-%m-%d")


class PaperBroker:
    def __init__(self, state_path="paper_state.json", capital=1_000_000.0, reset=False):
        self.state_path = state_path
        fresh = {"cash": capital, "start_capital": capital, "next_id": 1,
                 "orders": [], "positions": {}, "trades": [], "day": _today()}
        if reset or not os.path.exists(state_path):
            self.s = fresh
            self._save()
            return
        self.s = json.load(open(state_path))
        self.s.setdefault("day", _today())
        if self.s["day"] != _today():
            # New session: DAY-validity stops would have been cancelled by the exchange;
            # GTT stops survive overnight across sessions.
            for o in self.s["orders"]:
                if o["status"] == "pending" and o.get("validity", "DAY") != "GTT":
                    o["status"] = "expired"
                    o["expired_at"] = _now()
            self.s["day"] = _today()
            self._save()

    def _save(self):
        json.dump(self.s, open(self.state_path, "w"), indent=2)

    def _oid(self):
        oid = f"P{self.s['next_id']:06d}"
        self.s["next_id"] += 1
        return oid

    # ---- order placement (return order id) ----
    def _place_stop(self, symbol, qty, trigger, side, order_tag="cupbot", validity="DAY", price=None):
        oid = self._oid()
        aligned_trig = align_tick(trigger)
        aligned_price = align_tick(price) if price is not None else aligned_trig
        self.s["orders"].append({
            "id": oid, "symbol": symbol.upper(), "qty": int(qty),
            "side": side, "type": "GTT" if validity == "GTT" else "SL-M",
            "trigger": aligned_trig, "price": aligned_price,
            "validity": validity,
            "tag": order_tag, "status": "pending", "placed_at": _now(),
        })
        self._save()
        return oid

    def place_buy_stop(self, symbol, qty, trigger, order_tag="cupbot"):
        return self._place_stop(symbol, qty, align_tick(trigger), "BUY", order_tag)

    def place_sell_stop(self, symbol, qty, trigger, order_tag="cupbot"):
        return self._place_stop(symbol, qty, align_tick(trigger), "SELL", order_tag)

    def place_buy_gtt(self, symbol, qty, trigger, price=None, order_tag="cupbot"):
        return self._place_stop(
            symbol, qty, align_tick(trigger), "BUY", order_tag,
            validity="GTT", price=align_tick(price) if price is not None else None,
        )

    def place_sell_gtt(self, symbol, qty, trigger, price=None, order_tag="cupbot"):
        return self._place_stop(
            symbol, qty, align_tick(trigger), "SELL", order_tag,
            validity="GTT", price=align_tick(price) if price is not None else None,
        )

    def modify_stop(self, order_id, new_trigger, symbol=None, qty=None, order_tag=None):
        aligned = align_tick(new_trigger)
        for o in self.s["orders"]:
            if o["id"] == order_id and o["status"] == "pending":
                o["trigger"] = aligned
                o["price"] = aligned
                if qty is not None:
                    o["qty"] = int(qty)
                o["modified_at"] = _now()
        self._save()

    def modify_stop_qty(self, order_id, new_qty, new_trigger, symbol=None, order_tag=None):
        """Shrink a resting stop's quantity and reset its trigger in one step.
        symbol/order_tag accepted (unused) for interface parity with LiveBroker,
        whose fallback path needs them to re-place."""
        aligned = align_tick(new_trigger)
        for o in self.s["orders"]:
            if o["id"] == order_id and o["status"] == "pending":
                o["qty"] = int(new_qty)
                o["trigger"] = aligned
                o["price"] = aligned
                o["modified_at"] = _now()
        self._save()

    def replace_stop(self, order_id, new_trigger, new_qty=None, symbol=None, order_tag=None):
        """Replace a protective stop with zero naked window (place new first, then cancel old)."""
        aligned = align_tick(new_trigger)
        old = next((o for o in self.s["orders"] if o["id"] == order_id), None)
        sym = (symbol or (old or {}).get("symbol") or "").upper()
        q = int(new_qty if new_qty is not None else (old or {}).get("qty") or 1)
        tag = order_tag or (old or {}).get("tag") or "cupbot"
        val = (old or {}).get("validity", "GTT")
        new_id = self._place_stop(sym, q, aligned, "SELL", tag, validity=val)
        self.cancel(order_id)
        return {"s": "ok", "id": new_id}

    def cancel(self, order_id):
        for o in self.s["orders"]:
            if o["id"] == order_id and o["status"] == "pending":
                o["status"] = "cancelled"
        self._save()

    def market_sell(self, symbol, qty, price, order_tag=None):
        """Immediate sell (used for partial booking). order_tag accepted (unused)
        for interface parity with LiveBroker."""
        self._fill("SELL", symbol.upper(), int(qty), float(price), reason="PARTIAL")

    # ---- simulation step: process pending stops against a price map ----
    def feed(self, prices):
        """prices: {SYMBOL: ltp}. Fills any pending stop whose trigger is crossed.
        Returns list of fill dicts that happened this tick."""
        fills = []
        for o in self.s["orders"]:
            if o["status"] != "pending":
                continue
            ltp = prices.get(o["symbol"])
            if ltp is None:
                continue
            hit = (o["side"] == "BUY" and ltp >= o["trigger"]) or \
                  (o["side"] == "SELL" and ltp <= o["trigger"])
            if hit:
                o["status"] = "filled"
                o["filled_at"] = _now()
                o["fill_price"] = float(ltp)
                reason = "ENTRY" if o["side"] == "BUY" else "STOP_EXIT"
                self._fill(o["side"], o["symbol"], o["qty"], float(ltp), reason=reason, order_id=o["id"])
                fills.append({"symbol": o["symbol"], "side": o["side"], "qty": o["qty"],
                              "price": float(ltp), "reason": reason})
        self._save()
        return fills

    def _fill(self, side, symbol, qty, price, reason, order_id=None):
        pos = self.s["positions"].get(symbol)
        if side == "BUY":
            if pos:
                new_qty = pos["qty"] + qty
                pos["avg"] = (pos["avg"] * pos["qty"] + price * qty) / new_qty
                pos["qty"] = new_qty
            else:
                self.s["positions"][symbol] = {"qty": qty, "avg": price, "opened_at": _now()}
            self.s["cash"] -= price * qty
            self.s["trades"].append({"t": _now(), "symbol": symbol, "side": "BUY",
                                     "qty": qty, "price": price, "reason": reason, "pnl": 0})
        else:  # SELL
            entry = pos["avg"] if pos else price
            pnl = round((price - entry) * qty, 2)
            self.s["cash"] += price * qty
            self.s["trades"].append({"t": _now(), "symbol": symbol, "side": "SELL",
                                     "qty": qty, "price": price, "reason": reason, "pnl": pnl})
            if pos:
                pos["qty"] -= qty
                if pos["qty"] <= 0:
                    del self.s["positions"][symbol]

    # ---- queries ----
    def positions(self):
        return [{"symbol": s, **p} for s, p in self.s["positions"].items()]

    def open_orders(self, symbol=None, mine_only=False):
        # every paper order is ours, so mine_only is accepted for interface parity
        return [dict(o, mine=True) for o in self.s["orders"]
                if o["status"] == "pending" and (symbol is None or o["symbol"] == symbol.upper())]

    def report(self):
        trades = self.s["trades"]
        realized = round(sum(t["pnl"] for t in trades), 2)
        wins = [t for t in trades if t["side"] == "SELL" and t["pnl"] > 0]
        losses = [t for t in trades if t["side"] == "SELL" and t["pnl"] < 0]
        return {
            "mode": "PAPER",
            "start_capital": self.s["start_capital"],
            "cash": round(self.s["cash"], 2),
            "realized_pnl": realized,
            "open_positions": self.positions(),
            "trades": trades,
            "sell_wins": len(wins), "sell_losses": len(losses),
        }


class LiveBroker:
    """Same interface as PaperBroker, routed to real Fyers.

    Protective sell-stops use Fyers GTT orders (POST /gtt/orders/sync) when the
    client supports ``place_sell_gtt`` (or ``use_gtt=True``), so multi-day
    positions remain protected across trading sessions instead of expiring at
    the 15:30 IST close.

    Replacing/moving a protective stop NEVER leaves a naked window:
      1. In-place modify is attempted first (0 window).
      2. When in-place modify is unsupported or rejected, ``replace_stop`` places
         and confirms the replacement stop FIRST, and only then cancels the old
         stop. If cancelling the old stop is unconfirmed, the replacement stop
         is rolled back and an exception is raised.
    """

    # Fyers v3 order status codes: 1=Cancelled 2=Traded/Filled 4=Transit 5=Rejected 6=Pending
    OPEN_STATUS = {4, 6}
    FILLED_STATUS = 2
    REJECTED_STATUS = 5
    TYPE_LIMIT = 1
    TYPE_MARKET = 2
    TYPE_SLM = 3
    TYPE_SLL = 4               # Fyers converts type=3 SL-M into type=4 SL-L (with MPP limitPrice) in orderbook!
    STOP_TYPES = {3, 4}
    ORDERBOOK_TTL = 3.0        # seconds

    _CANCEL_TOLERABLE_MARKERS = (
        "not found", "no such", "does not exist", "not open",
        "already", "filled", "completed", "cancelled", "canceled",
    )

    def __init__(self, client, tag="cup", state_path="live_state.json", use_gtt=None):
        self.c = client
        self.tag = str(tag)[:20]
        self.state_path = state_path
        self.use_gtt = bool(hasattr(client, "place_sell_gtt")) if use_gtt is None else bool(use_gtt)
        self.s = {"day": _today(), "seen": [], "ours": [], "stops": {}}
        if os.path.exists(state_path):
            try:
                self.s = json.load(open(state_path))
            except Exception:
                pass
        self.s.setdefault("seen", [])
        self.s.setdefault("ours", [])
        self.s.setdefault("stops", {})
        if self.s.get("day") != _today():
            # Preserve GTT stops across trading days (they survive overnight on Fyers);
            # drop only non-GTT ids from previous sessions.
            gtt_stops = {
                oid: meta for oid, meta in (self.s.get("stops") or {}).items()
                if isinstance(meta, dict) and meta.get("gtt")
            }
            self.s = {
                "day": _today(),
                "seen": [],
                "ours": list(gtt_stops.keys()),
                "stops": gtt_stops,
            }
        self._ob = None
        self._ob_at = 0.0
        self._gtt_ob = None
        self._gtt_ob_at = 0.0
        self._warned_untagged = False
        self.rejected_orders = []
        self._save()

    def _save(self):
        json.dump(self.s, open(self.state_path, "w"), indent=2)

    def _remember(self, order_id, symbol=None, qty=None, trigger=None, side=None, order_tag=None, is_gtt=False):
        """Track ids we placed (plus stop metadata for zero-naked-window replacement)."""
        oid = str(order_id)
        if not oid:
            raise RuntimeError("broker returned empty order id")
        if oid not in self.s["ours"]:
            self.s["ours"].append(oid)
        if symbol is not None:
            self.s.setdefault("stops", {})[oid] = {
                "symbol": str(symbol).upper(),
                "qty": int(qty) if qty is not None else 0,
                "trigger": float(trigger) if trigger is not None else 0.0,
                "side": str(side or "SELL").upper(),
                "tag": str(order_tag or self.tag),
                "gtt": bool(is_gtt),
            }
        self._save()
        return oid

    @staticmethod
    def _extract_id(resp, what="order"):
        if isinstance(resp, str) and resp.strip():
            return resp.strip()
        if isinstance(resp, dict):
            if str(resp.get("s", "ok")).lower() != "ok":
                raise RuntimeError(
                    f"{what} failed: code={resp.get('code')} msg={resp.get('message')} raw={resp}"
                )
            oid = resp.get("id") or (resp.get("data") or {}).get("id")
            if oid:
                return str(oid)
        raise RuntimeError(f"{what}: no order id in response {resp!r}")

    @classmethod
    def _is_cancel_confirmed(cls, cancel_res) -> bool:
        if isinstance(cancel_res, dict):
            if str(cancel_res.get("s", "")).lower() == "ok":
                return True
            msg = str(cancel_res.get("message", "")).lower()
            return any(m in msg for m in cls._CANCEL_TOLERABLE_MARKERS)
        return False

    # ---- orderbook cache ----
    def _invalidate(self):
        self._ob = None
        self._gtt_ob = None

    def _orderbook(self):
        """Cached /orders rows. Returns [] (or the stale cache) on a read failure."""
        if self._ob is not None and (time.time() - self._ob_at) < self.ORDERBOOK_TTL:
            return self._ob
        try:
            resp = self.c.orderbook()
        except Exception as e:
            print(f"[warn] orderbook read failed: {e}")
            return self._ob if self._ob is not None else []
        rows = (resp.get("orderBook") or []) if isinstance(resp, dict) else []
        self._ob, self._ob_at = rows, time.time()
        return rows

    def _gtt_orderbook(self):
        """Cached /gtt/orders rows. Returns [] (or the stale cache) on a read failure."""
        if self._gtt_ob is not None and (time.time() - self._gtt_ob_at) < self.ORDERBOOK_TTL:
            return self._gtt_ob
        gtt_fn = getattr(self.c, "gtt_orderbook", None)
        if gtt_fn is None and hasattr(self.c, "fy"):
            gtt_fn = getattr(self.c.fy, "gtt_orderbook", None)
        if gtt_fn is None:
            return []
        try:
            resp = gtt_fn()
        except Exception as e:
            print(f"[warn] gtt_orderbook read failed: {e}")
            return self._gtt_ob if self._gtt_ob is not None else []
        rows = (resp.get("orderBook") or []) if isinstance(resp, dict) else []
        self._gtt_ob, self._gtt_ob_at = rows, time.time()
        return rows

    @staticmethod
    def _int(v):
        try:
            return int(v)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _sym(raw):
        return str(raw or "").split(":")[-1].rsplit("-", 1)[0].upper()

    def _mine(self, o):
        """True if this orderbook/GTT row is ours: it carries our strategy tag, or its
        id is one we placed. Note: Fyers /orders echoes 'orderTag' ('1:cup'), whereas
        /gtt/orders echoes lowercase 'ordertag' ('1:GTTcup')."""
        oid = str(o.get("id") or "")
        if oid and (oid in self.s["ours"] or oid in self.s.get("stops", {})):
            return True
        tag = o.get("orderTag") or o.get("orderTag1") or o.get("ordertag") or ""
        return bool(self.tag) and self.tag in str(tag)

    def _resolve_stop_meta(self, order_id, symbol=None, qty=None, order_tag=None):
        oid = str(order_id)
        stored = (self.s.get("stops") or {}).get(oid) or {}
        sym = symbol or stored.get("symbol")
        q = qty if qty is not None else stored.get("qty")
        tag = order_tag or stored.get("tag") or self.tag
        is_gtt = bool(stored.get("gtt", self.use_gtt))
        if not sym or not q:
            for o in self.open_orders():
                if str(o.get("id")) == oid:
                    sym = sym or o.get("symbol")
                    q = q or o.get("qty")
                    if o.get("validity") == "GTT":
                        is_gtt = True
                    break
        return (str(sym).upper() if sym else None), (int(q) if q else None), str(tag), is_gtt

    # ---- order placement ----
    def place_buy_stop(self, symbol, qty, trigger, order_tag="cupbot"):
        aligned = align_tick(trigger)
        oid = self.c.place_buy_stop(symbol, qty, aligned, order_tag=order_tag)
        self._invalidate()
        return self._remember(oid, symbol=symbol, qty=qty, trigger=aligned, side="BUY", order_tag=order_tag, is_gtt=False)

    def place_buy_gtt(self, symbol, qty, trigger, price=None, order_tag="cupbot"):
        aligned = align_tick(trigger)
        aligned_price = align_tick(price) if price is not None else aligned
        if not hasattr(self.c, "place_buy_gtt"):
            raise RuntimeError(f"buy-gtt {symbol} unsupported: client has no place_buy_gtt() (refusing to fall back to DAY)")
        resp = self.c.place_buy_gtt(symbol, qty, aligned, price=aligned_price, order_tag=order_tag)
        oid = self._extract_id(resp, f"buy-gtt {symbol}")
        self._invalidate()
        return self._remember(oid, symbol=symbol, qty=qty, trigger=aligned, side="BUY", order_tag=order_tag, is_gtt=True)

    def place_sell_gtt(self, symbol, qty, trigger, price=None, order_tag="cupbot"):
        aligned = align_tick(trigger)
        aligned_price = align_tick(price) if price is not None else aligned
        if not hasattr(self.c, "place_sell_gtt"):
            raise RuntimeError(f"sell-gtt {symbol} unsupported: client has no place_sell_gtt() (refusing to fall back to DAY)")
        resp = self.c.place_sell_gtt(symbol, qty, aligned, price=aligned_price, order_tag=order_tag)
        oid = self._extract_id(resp, f"sell-gtt {symbol}")
        self._invalidate()
        return self._remember(oid, symbol=symbol, qty=qty, trigger=aligned, side="SELL", order_tag=order_tag, is_gtt=True)

    def place_sell_stop(self, symbol, qty, trigger, order_tag="cupbot"):
        """Place a protective stop-loss.
        When ``self.use_gtt`` is True (default for real FyersClient), places a
        GTT protective stop via ``place_sell_gtt`` and NEVER falls back to DAY
        on failure (raises immediately)."""
        aligned = align_tick(trigger)
        if self.use_gtt:
            return self.place_sell_gtt(symbol, qty, aligned, order_tag=order_tag)
        oid = self.c.place_sell_stop(symbol, qty, aligned, order_tag=order_tag)
        self._invalidate()
        return self._remember(oid, symbol=symbol, qty=qty, trigger=aligned, side="SELL", order_tag=order_tag, is_gtt=False)

    def replace_stop(self, order_id, new_trigger, new_qty=None, symbol=None, order_tag=None):
        """Replace a protective stop with ZERO naked window:
        1. Places and confirms the new protective stop FIRST.
        2. Cancels ``order_id`` ONLY after the replacement is confirmed resting.
        3. If cancelling ``order_id`` is unconfirmed, rolls back the new stop and raises.
        """
        aligned_trigger = align_tick(new_trigger)
        sym, resolved_qty, resolved_tag, is_gtt = self._resolve_stop_meta(
            order_id, symbol=symbol, qty=new_qty, order_tag=order_tag
        )
        if not sym or not resolved_qty:
            raise RuntimeError(
                f"replace_stop({order_id}): missing symbol={sym!r} or qty={resolved_qty!r} for replacement"
            )
        if is_gtt and hasattr(self.c, "place_sell_gtt"):
            new_id = self.place_sell_gtt(sym, resolved_qty, aligned_trigger, order_tag=resolved_tag)
        else:
            oid = self.c.place_sell_stop(sym, resolved_qty, aligned_trigger, order_tag=resolved_tag)
            self._invalidate()
            new_id = self._remember(
                oid, symbol=sym, qty=resolved_qty, trigger=aligned_trigger,
                side="SELL", order_tag=resolved_tag, is_gtt=False
            )

        cancel_res = self.cancel(order_id)
        if not self._is_cancel_confirmed(cancel_res):
            # Roll back replacement so we never leave two stops stacked, while
            # old_id remains active (0 unprotected window).
            try:
                self.cancel(new_id)
            except Exception:
                pass
            raise RuntimeError(
                f"cancel of {order_id} unconfirmed during stop replacement ({cancel_res!r}); "
                f"rolled back replacement {new_id}"
            )
        return {"s": "ok", "id": str(new_id)}

    def modify_stop(self, order_id, new_trigger, symbol=None, qty=None, order_tag=None):
        """Move a resting protective stop's trigger price with zero naked window.
        For GTT orders (when modify_gtt_order is available and qty is known), modifies
        via PATCH /gtt/orders/sync; for regular orders, via PATCH /orders/sync.
        If in-place modify is rejected, falls back to ``replace_stop`` (place new
        FIRST, confirm, then cancel old, with rollback if cancel fails)."""
        aligned_trigger = align_tick(new_trigger)
        sym, resolved_qty, resolved_tag, is_gtt = self._resolve_stop_meta(
            order_id, symbol=symbol, qty=qty, order_tag=order_tag
        )
        try:
            if is_gtt and hasattr(self.c, "modify_gtt_order") and resolved_qty:
                r = self.c.modify_gtt_order(
                    order_id,
                    aligned_trigger,
                    int(resolved_qty),
                    symbol=sym or "NSE:MODIFY-EQ",
                    order_tag=resolved_tag,
                )
            else:
                r = self.c.modify_order(order_id, stop_price=aligned_trigger)
            if not (isinstance(r, dict) and str(r.get("s", "")).lower() == "ok"):
                raise RuntimeError(f"modify_stop {order_id} returned {r!r}")
            self._invalidate()
            oid = str(order_id)
            if oid in self.s.get("stops", {}):
                self.s["stops"][oid]["trigger"] = aligned_trigger
                self._save()
            return r
        except Exception as e:
            if not sym or not resolved_qty:
                raise
            print(f"[warn] in-place stop modify rejected ({e}); "
                  f"replacing-then-cancelling for {sym} (no naked window)")
            return self.replace_stop(
                order_id,
                aligned_trigger,
                new_qty=resolved_qty,
                symbol=sym,
                order_tag=resolved_tag,
            )

    def modify_stop_qty(self, order_id, new_qty, new_trigger, symbol=None, order_tag=None):
        """Shrink/update a resting stop's qty and trigger together with zero naked window.

        Tries a single combined in-place modify first (0 window). If rejected,
        falls back to ``replace_stop``: places and confirms the replacement stop
        FIRST, then cancels ``order_id``, rolling back the replacement if the
        cancel cannot be confirmed.
        """
        aligned_trigger = align_tick(new_trigger)
        sym, _, resolved_tag, is_gtt = self._resolve_stop_meta(
            order_id, symbol=symbol, qty=new_qty, order_tag=order_tag
        )
        try:
            if is_gtt and hasattr(self.c, "modify_gtt_order"):
                r = self.c.modify_gtt_order(
                    order_id,
                    aligned_trigger,
                    int(new_qty),
                    symbol=sym or "NSE:MODIFY-EQ",
                    order_tag=resolved_tag,
                )
            else:
                r = self.c.modify_order(order_id, stop_price=aligned_trigger, qty=int(new_qty))
            if not (isinstance(r, dict) and str(r.get("s", "")).lower() == "ok"):
                raise RuntimeError(f"modify_stop_qty {order_id} returned {r!r}")
            self._invalidate()
            oid = str(order_id)
            if oid in self.s.get("stops", {}):
                self.s["stops"][oid]["qty"] = int(new_qty)
                self.s["stops"][oid]["trigger"] = aligned_trigger
                self._save()
            return r
        except Exception as e:
            if not sym:
                raise
            print(f"[warn] combined qty+trigger modify rejected ({e}); "
                  f"replacing-then-cancelling for {sym} (no naked window)")
            return self.replace_stop(
                order_id,
                aligned_trigger,
                new_qty=int(new_qty),
                symbol=sym,
                order_tag=resolved_tag,
            )

    def cancel(self, order_id):
        oid = str(order_id)
        stored = (self.s.get("stops") or {}).get(oid) or {}
        is_gtt = bool(stored.get("gtt"))
        if not is_gtt and hasattr(self.c, "cancel_gtt_order"):
            for g in self._gtt_orderbook():
                if str(g.get("id")) == oid:
                    is_gtt = True
                    break
        if is_gtt and hasattr(self.c, "cancel_gtt_order"):
            r = self.c.cancel_gtt_order(order_id)
            if isinstance(r, dict) and r.get("code") == -51 and hasattr(self.c, "cancel_order"):
                r = self.c.cancel_order(order_id)
        else:
            r = self.c.cancel_order(order_id)
            if isinstance(r, dict) and r.get("code") == -51 and hasattr(self.c, "cancel_gtt_order"):
                r = self.c.cancel_gtt_order(order_id)
        self._invalidate()
        if self._is_cancel_confirmed(r):
            self.s.get("stops", {}).pop(oid, None)
            self._save()
        return r

    def market_sell(self, symbol, qty, price=None, order_tag=None):
        oid = self.c.place_market_sell(symbol, qty, order_tag=order_tag or self.tag)
        self._invalidate()
        return self._remember(oid)

    # ---- fill reconciliation (bot.py's primary source of ENTRY/STOP_EXIT events;
    # bot.py._reconcile_live() is the secondary safety net — see class docstring) ----
    def feed(self, prices=None):
        """Returns fill dicts for tagged orders that completed since the last call.

        Fyers v3 empirical orderbook note:
        - When placing SL-M (type=3), Fyers converts the resting order in /orders
          to type=4 (SL-L with Market Price Protection limitPrice) with stopPrice > 0.
        - Market sell (type=2) is converted to type=1 (LIMIT with MPP) with stopPrice == 0.
        Therefore both type=3 and type=4 (with stopPrice > 0) are recognized as stop fills,
        while partial-book market sells (type=2 or type=1 with stopPrice == 0) are ignored.
        Also surfaces and alerts any order of ours that landed in status=5 (Rejected).
        """
        fills = []
        rows = self._orderbook()
        untagged_fills = 0

        for o in rows:
            oid = str(o.get("id") or "")
            if not oid or oid in self.s["seen"]:
                continue
            status = self._int(o.get("status"))
            if not self._mine(o):
                if status == self.FILLED_STATUS:
                    untagged_fills += 1
                continue

            if status == self.REJECTED_STATUS:
                self.s["seen"].append(oid)
                sym = self._sym(o.get("symbol"))
                msg = o.get("message") or "order rejected in orderbook"
                err_str = f"order {oid} ({sym}) rejected in orderbook: status=5 message={msg!r}"
                print(f"[error] {err_str}", flush=True)
                self.rejected_orders.append({"id": oid, "symbol": sym, "status": 5, "message": msg})
                try:
                    import notify
                    if hasattr(notify, "error"):
                        notify.error("LIVE", sym or oid, err_str)
                except Exception:
                    pass
                continue

            if status != self.FILLED_STATUS:
                continue

            self.s["seen"].append(oid)          # mark before deciding — never replay
            otype = self._int(o.get("type"))
            side = self._int(o.get("side"))
            stop_px = 0.0
            try:
                stop_px = float(o.get("stopPrice") or 0.0)
            except (TypeError, ValueError):
                stop_px = 0.0
            is_stop_fill = (otype == self.TYPE_SLM) or (otype == self.TYPE_SLL and stop_px > 0)
            if not is_stop_fill:
                continue                         # partial-book market sell etc.

            qty = self._int(o.get("filledQty")) or self._int(o.get("qty")) or 0
            px = o.get("tradedPrice") or o.get("avgPrice") or o.get("stopPrice")
            try:
                px = float(px)
            except (TypeError, ValueError):
                px = 0.0
            if qty <= 0 or px <= 0:
                print(f"[warn] filled order {oid} has qty={qty} px={px}; skipping event")
                continue

            fills.append({
                "symbol": self._sym(o.get("symbol")),
                "side": "BUY" if side == 1 else "SELL",
                "qty": qty,
                "price": px,
                "reason": "ENTRY" if side == 1 else "STOP_EXIT",
            })

        # Also check /gtt/orders for triggered GTT stops (ord_status == 2)
        filled_syms_sides = {(f["symbol"], f["side"]) for f in fills}
        for g in self._gtt_orderbook():
            gid = str(g.get("id") or "")
            if not gid or gid in self.s["seen"]:
                continue
            g_status = self._int(g.get("ord_status") if g.get("ord_status") is not None else g.get("status"))
            if not self._mine(g):
                continue
            if g_status == self.REJECTED_STATUS:
                self.s["seen"].append(gid)
                sym = self._sym(g.get("symbol"))
                msg = g.get("oms_msg") or g.get("message") or "GTT order rejected"
                err_str = f"GTT order {gid} ({sym}) rejected: ord_status=5 message={msg!r}"
                print(f"[error] {err_str}", flush=True)
                self.rejected_orders.append({"id": gid, "symbol": sym, "status": 5, "message": msg})
                try:
                    import notify
                    if hasattr(notify, "error"):
                        notify.error("LIVE", sym or gid, err_str)
                except Exception:
                    pass
                continue
            if g_status != self.FILLED_STATUS:
                continue
            self.s["seen"].append(gid)
            side_int = self._int(g.get("tran_side") if g.get("tran_side") is not None else g.get("side"))
            side_str = "BUY" if side_int == 1 else "SELL"
            sym = self._sym(g.get("symbol"))
            if (sym, side_str) in filled_syms_sides:
                continue
            qty = self._int(g.get("qty")) or 0
            px = g.get("price_limit") or g.get("price_trigger") or g.get("stopPrice")
            try:
                px = float(px)
            except (TypeError, ValueError):
                px = 0.0
            if qty > 0 and px > 0:
                fills.append({
                    "symbol": sym,
                    "side": side_str,
                    "qty": qty,
                    "price": px,
                    "reason": "ENTRY" if side_str == "BUY" else "STOP_EXIT",
                })

        if untagged_fills and not self._warned_untagged:
            self._warned_untagged = True
            print(f"[warn] {untagged_fills} filled order(s) in the book carry no '{self.tag}' "
                  f"orderTag and were not placed by this session — ignored by reconciliation. "
                  f"If these are ours, the orderTag is not being echoed back; check the orderbook "
                  f"field names with test_live_order.py.")

        self._save()
        return fills

    # ---- queries ----
    def positions(self):
        resp = self.c.positions()
        out = []
        for p in ((resp.get("netPositions") or []) if isinstance(resp, dict) else []):
            netqty = self._int(p.get("netQty")) or 0
            if netqty > 0:
                avg = p.get("avgPrice") or p.get("netAvg") or 0
                out.append({"symbol": self._sym(p.get("symbol")),
                            "qty": int(netqty), "avg": float(avg or 0)})
        return out

    def open_orders(self, symbol=None, mine_only=False):
        out = []
        seen_ids = set()
        for o in self._orderbook():
            if self._int(o.get("status")) not in self.OPEN_STATUS:
                continue
            sym = self._sym(o.get("symbol"))
            if symbol is not None and sym != str(symbol).upper():
                continue
            mine = self._mine(o)
            if mine_only and not mine:
                continue
            oid = str(o.get("id"))
            seen_ids.add(oid)
            out.append({"id": oid, "symbol": sym,
                        "side": "BUY" if self._int(o.get("side")) == 1 else "SELL",
                        "trigger": o.get("stopPrice"), "qty": o.get("qty"),
                        "mine": mine})
        for g in self._gtt_orderbook():
            g_status = self._int(g.get("ord_status") if g.get("ord_status") is not None else g.get("status"))
            if g_status not in self.OPEN_STATUS:
                continue
            sym = self._sym(g.get("symbol"))
            if symbol is not None and sym != str(symbol).upper():
                continue
            mine = self._mine(g)
            if mine_only and not mine:
                continue
            gid = str(g.get("id"))
            if gid in seen_ids:
                continue
            seen_ids.add(gid)
            side_int = self._int(g.get("tran_side") if g.get("tran_side") is not None else g.get("side"))
            trig = g.get("price_trigger") if g.get("price_trigger") is not None else g.get("stopPrice")
            out.append({"id": gid, "symbol": sym,
                        "side": "BUY" if side_int == 1 else "SELL",
                        "trigger": trig, "price": g.get("price_limit"),
                        "qty": g.get("qty"), "validity": "GTT",
                        "mine": mine})
        return out

    def report(self):
        return {"mode": "LIVE", "realized_pnl": 0, "sell_wins": 0, "sell_losses": 0,
                "open_positions": self.positions(),
                "note": "live realized P&L: check Fyers tradebook"}
