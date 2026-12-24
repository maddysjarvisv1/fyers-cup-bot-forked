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
            # New session: DAY-validity stops would have been cancelled by the exchange.
            # Keep positions, cash, trades; expire resting orders.
            for o in self.s["orders"]:
                # A DAY stop dies with the session; a GTT rests until cancelled or
                # filled. Expiring a GTT here would leave the paper position naked
                # overnight — the exact failure the live GTT switch fixed.
                if o["status"] == "pending" and o.get("kind") != "GTT":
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
    def _place_stop(self, symbol, qty, trigger, side, order_tag="cupbot", kind="DAY"):
        oid = self._oid()
        self.s["orders"].append({
            "id": oid, "symbol": symbol.upper(), "qty": int(qty),
            "side": side, "type": "SL-M", "trigger": align_tick(trigger),
            "tag": order_tag, "status": "pending", "placed_at": _now(),
            "kind": kind,
        })
        self._save()
        return oid

    def place_buy_stop(self, symbol, qty, trigger, order_tag="cupbot"):
        return self._place_stop(symbol, qty, align_tick(trigger), "BUY", order_tag)

    def place_sell_stop(self, symbol, qty, trigger, order_tag="cupbot"):
        return self._place_stop(symbol, qty, align_tick(trigger), "SELL", order_tag)

    def place_sell_stop_gtt(self, symbol, qty, trigger, order_tag="cupbot"):
        """Protective SELL stop that SURVIVES the daily close (GTT).

        Mirrors LiveBroker.place_sell_stop_gtt. bot._place_sell() places every
        protective stop through this call, so without it PAPER mode raised
        AttributeError on every entry and could not open a position at all.
        """
        return self._place_stop(symbol, qty, align_tick(trigger), "SELL", order_tag,
                                kind="GTT")

    def gtt_stops(self, symbol=None):
        """Resting GTT stops, normalised like LiveBroker.gtt_stops.

        A standing SL lives in the GTT book, not the orderbook, so the bot reads this
        before concluding a position has no stop.
        """
        out = []
        for o in self.s["orders"]:
            if o.get("kind") != "GTT" or o["status"] != "pending":
                continue
            if symbol is not None and o["symbol"] != str(symbol).upper():
                continue
            out.append({"id": o["id"], "symbol": o["symbol"], "side": o["side"],
                        "qty": o["qty"], "trigger": o.get("trigger"),
                        "limit": o.get("limit")})
        return out

    def modify_stop(self, order_id, new_trigger):
        aligned = align_tick(new_trigger)
        for o in self.s["orders"]:
            if o["id"] == order_id and o["status"] == "pending":
                o["trigger"] = aligned
                o["modified_at"] = _now()
        self._save()

    def modify_stop_qty(self, order_id, new_qty, new_trigger, symbol=None, order_tag=None):
        """Shrink a resting stop's quantity and reset its trigger in one step.
        symbol/order_tag accepted (unused) for interface parity with LiveBroker,
        whose fallback path needs them to re-place after a cancel."""
        aligned = align_tick(new_trigger)
        for o in self.s["orders"]:
            if o["id"] == order_id and o["status"] == "pending":
                o["qty"] = int(new_qty)
                o["trigger"] = aligned
                o["modified_at"] = _now()
        self._save()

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

    Fills happen at the broker, so feed() reconciles the Fyers orderbook against
    the ids we have already processed and synthesises the fill events bot.py needs.
    bot.py additionally cross-checks against positions() every cycle (see
    CupBot._reconcile_live) — that is deliberate defense in depth: feed() gives an
    accurate fill price from the orderbook, positions()-diffing catches anything
    feed() misses (a tag that Fyers doesn't echo, an orderbook row that aged out
    before we polled). Neither is trusted alone.

    The orderbook is fetched at most once every ORDERBOOK_TTL seconds and is
    invalidated immediately after any order write, so a cycle that touches N
    symbols costs one API call instead of N (Fyers rate limits are per-second).
    """

    # Fyers v3 order status codes: 1=Cancelled 2=Traded/Filled 4=Transit 5=Rejected 6=Pending
    OPEN_STATUS = {4, 6}
    FILLED_STATUS = 2
    TYPE_SLM = 3
    TYPE_MARKET = 2
    ORDERBOOK_TTL = 3.0        # seconds

    def __init__(self, client, tag="cup", state_path="live_state.json"):
        self.c = client
        self.tag = str(tag)[:20]
        self.state_path = state_path
        self.s = {"day": _today(), "seen": [], "ours": []}
        if os.path.exists(state_path):
            try:
                self.s = json.load(open(state_path))
            except Exception:
                pass
        if self.s.get("day") != _today():
            self.s = {"day": _today(), "seen": [], "ours": []}
        self.s.setdefault("seen", [])
        self.s.setdefault("ours", [])
        self._ob = None
        self._ob_at = 0.0
        self._pos_cache = None
        self._pos_at = 0.0
        self._pos_last_count = 0
        self._warned_untagged = False
        self._save()

    def _save(self):
        json.dump(self.s, open(self.state_path, "w"), indent=2)

    def _remember(self, order_id, kind=None):
        """Track ids we placed, so reconciliation still works if Fyers does not
        echo orderTag back in the orderbook.

        `kind="gtt"` records that the id is a GTT. GTTs use their own modify/cancel
        endpoints — a GTT id is rejected with code=-51 "invalid order id" on the plain
        order endpoints, which is why a GTT stop could never be moved.
        """
        oid = str(order_id)
        if oid and oid not in self.s["ours"]:
            self.s["ours"].append(oid)
            self._save()
        if kind == "gtt" and oid:
            gtts = self.s.setdefault("gtt", [])
            if oid not in gtts:
                gtts.append(oid)
                self._save()
        return oid

    def _is_gtt(self, order_id):
        return str(order_id) in set(self.s.get("gtt") or [])

    def mark_gtt(self, order_id):
        """Record an id as a GTT we did not place ourselves (adopted from the GTT book).

        GTTs use their own modify/cancel endpoints; without this the broker would route
        an adopted stop's modify to the plain order endpoint, which Fyers rejects with
        code=-51 "invalid order id".
        """
        return self._remember(order_id, kind="gtt")

    # ---- orderbook cache ----
    def _invalidate(self):
        self._ob = None
        self._pos_cache = None     # an order write can change positions

    def _orderbook(self):
        """Cached orderbook rows. Returns [] (or the stale cache) on a read
        failure — never raises, since a transient read failure must not be
        confused with "no orders exist" by callers that diff against it."""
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
        """True if this orderbook row is ours: it carries our strategy tag, or its
        id is one we placed this session. Fyers echoes the tag as orderTag; some
        builds nest it — check both."""
        oid = str(o.get("id") or "")
        if oid and oid in self.s["ours"]:
            return True
        tag = o.get("orderTag") or o.get("orderTag1") or ""
        return bool(self.tag) and self.tag in str(tag)

    # ---- order placement ----
    def place_buy_stop(self, symbol, qty, trigger, order_tag="cupbot"):
        oid = self.c.place_buy_stop(symbol, qty, align_tick(trigger), order_tag=order_tag)
        self._invalidate()
        return self._remember(oid)

    def place_sell_stop(self, symbol, qty, trigger, order_tag="cupbot"):
        oid = self.c.place_sell_stop(symbol, qty, align_tick(trigger), order_tag=order_tag)
        self._invalidate()
        return self._remember(oid)

    def place_sell_stop_gtt(self, symbol, qty, trigger, order_tag="cupbot"):
        """Protective SELL stop that SURVIVES the daily close (GTT).

        Use this for CNC delivery positions instead of place_sell_stop: a DAY SL-M is
        rejected by Fyers for CNC and dies at every close, which is how a position ends
        up naked overnight. Returns the GTT id (string).
        """
        res = self.c.place_sell_gtt(symbol, qty, align_tick(trigger), order_tag=order_tag)
        self._invalidate()
        if not isinstance(res, dict) or res.get("s") != "ok":
            raise RuntimeError(f"sell-gtt {symbol} rejected: {res}")
        oid = str(res.get("id") or "")
        if not oid:
            raise RuntimeError(f"sell-gtt {symbol} returned no order id: {res}")
        return self._remember(oid, kind="gtt")

    def modify_stop(self, order_id, new_trigger, qty=None):
        # A GTT id is rejected on the plain order-modify endpoint (code=-51 "invalid
        # order id"); GTTs have their own endpoint, and that endpoint REQUIRES the leg
        # qty. Routing on the recorded kind is what lets breakeven and trailing actually
        # move a GTT-backed stop.
        if self._is_gtt(order_id):
            if not qty:
                qty = self._gtt_qty(order_id)
            r = self.c.modify_gtt(order_id, align_tick(new_trigger), qty=qty)
        else:
            r = self.c.modify_order(order_id, stop_price=align_tick(new_trigger))
        self._invalidate()
        return r

    def _gtt_qty(self, order_id):
        """The qty of a resting GTT, looked up by id (the modify endpoint needs it)."""
        try:
            for g in self.gtt_stops():
                if str(g.get("id")) == str(order_id):
                    return int(g.get("qty") or 0) or None
        except Exception:
            pass
        return None

    def modify_stop_qty(self, order_id, new_qty, new_trigger, symbol=None, order_tag=None):
        """Shrink a resting stop's qty and trigger together, so the remainder is
        never naked and never doubled-up during a partial book.

        Tries a single combined modify first (best case: no window at all where
        the position is unprotected). If Fyers rejects a combined qty+stopPrice
        modify on an SL-M — unverified either way; test_live_order.py is what
        proves it — falls back to cancel-then-replace, in that order and only
        once the cancel is CONFIRMED (never place-then-cancel: that would rest
        two SELL-stops on the same qty at once, i.e. an oversell/short risk if
        both fill). Returns a dict; on the fallback path it carries the new
        order id under "id" so the caller can update its stored sell_stop_id —
        the id changes on this path, unlike the atomic-modify path.
        """
        aligned_trigger = align_tick(new_trigger)
        try:
            r = self.c.modify_order(order_id, stop_price=aligned_trigger, qty=int(new_qty))
            self._invalidate()
            return r
        except Exception as e:
            if not symbol:
                # caller didn't pass what the fallback needs — surface the
                # original failure rather than silently doing nothing
                raise
            print(f"[warn] combined qty+trigger modify rejected ({e}); "
                  f"falling back to cancel-then-replace for {symbol}")
        cancel_res = self.c.cancel_order(order_id)
        self._invalidate()
        if not (isinstance(cancel_res, dict) and str(cancel_res.get("s", "")).lower() == "ok"):
            # cancel itself is unconfirmed — do NOT place a second stop on top
            # of one that may still be resting; let the caller's self-heal retry
            raise RuntimeError(f"cancel of {order_id} unconfirmed during qty-shrink "
                                f"({cancel_res!r}); refusing to place a second stop")
        new_id = self.place_sell_stop(symbol, new_qty, aligned_trigger, order_tag=order_tag or self.tag)
        return {"s": "ok", "id": new_id}

    def cancel(self, order_id):
        # GTT ids are not valid on the plain order-cancel endpoint (code=-51).
        if self._is_gtt(order_id):
            r = self.c.cancel_gtt(order_id)
        else:
            r = self.c.cancel_order(order_id)
        self._invalidate()
        return r

    def market_sell(self, symbol, qty, price=None, order_tag=None):
        oid = self.c.place_market_sell(symbol, qty, order_tag=order_tag or self.tag)
        self._invalidate()
        return self._remember(oid)

    # ---- fill reconciliation (bot.py's primary source of ENTRY/STOP_EXIT events;
    # bot.py._reconcile_live() is the secondary safety net — see class docstring) ----
    def feed(self, prices=None):
        """Returns fill dicts for tagged orders that completed since the last call.

        Only SL-M (type 3) rows produce events:
          BUY  type 3 -> ENTRY       (our breakout buy-stop)
          SELL type 3 -> STOP_EXIT   (our protective stop)
        SELL type 2 (our own partial-book market sell) is marked seen and ignored,
        otherwise bot.py would treat a partial as a full exit and drop the state.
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
            if status != self.FILLED_STATUS:
                continue

            self.s["seen"].append(oid)          # mark before deciding — never replay
            otype = self._int(o.get("type"))
            side = self._int(o.get("side"))
            if otype != self.TYPE_SLM:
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

        if untagged_fills and not self._warned_untagged:
            self._warned_untagged = True
            print(f"[warn] {untagged_fills} filled order(s) in the book carry no '{self.tag}' "
                  f"orderTag and were not placed by this session — ignored by reconciliation. "
                  f"If these are ours, the orderTag is not being echoed back; check the orderbook "
                  f"field names with test_live_order.py.")

        self._save()
        return fills

    # ---- queries ----
    POSITIONS_TTL = 2.0     # seconds; one cycle reads the books once, not four times

    def positions(self):
        """Live positions, merged from netPositions + the CNC holdings book.

        Guarded against the Fyers holdings THROTTLE: when the endpoint is called too
        often it answers s="ok" with NO rows. That empty answer is indistinguishable
        from "you hold nothing", and reading it as one is what made a live position
        vanish from the snapshot and get booked as an exit (live 2026-11-10: SONACOMS
        16 @873.5 recorded as sold @821.1 while the shares were held and the GTT was
        still resting). So: cache within a cycle, and if a read comes back empty right
        after a non-empty one, retry once and then RAISE rather than report flat.
        """
        now = time.monotonic()
        if self._pos_cache is not None and (now - self._pos_at) < self.POSITIONS_TTL:
            return self._pos_cache
        out = self._read_positions_once()
        if not out and self._pos_last_count:
            time.sleep(1.0)
            out = self._read_positions_once()
            if not out:
                raise RuntimeError(
                    "positions(): empty snapshot immediately after a non-empty one — "
                    "the holdings endpoint is throttling; refusing to report flat")
        self._pos_last_count = len(out)
        self._pos_cache = out
        self._pos_at = now
        return out

    @staticmethod
    def _require_ok_book(resp, name):
        if isinstance(resp, dict) and resp.get("s") == "ok":
            return resp
        code = resp.get("code") if isinstance(resp, dict) else None
        message = resp.get("message") if isinstance(resp, dict) else repr(resp)
        raise RuntimeError(f"{name} unavailable: {message} (code {code})")

    def _read_positions_once(self):
        resp = self._require_ok_book(self.c.positions(), "positions()")
        out = []
        seen = set()
        for p in ((resp.get("netPositions") or []) if isinstance(resp, dict) else []):
            netqty = self._int(p.get("netQty")) or 0
            if netqty > 0:
                avg = p.get("avgPrice") or p.get("netAvg") or 0
                sym = self._sym(p.get("symbol"))
                seen.add(sym)
                out.append({"symbol": sym, "qty": int(netqty), "avg": float(avg or 0)})
        # CNC delivery positions live in a SEPARATE book (`holdings()`), not netPositions.
        # Without merging them the bot cannot see — and therefore cannot protect — any
        # delivery position it opened: it logs the symbol as foreign, drops it from its
        # own state, and the protective stop is never re-placed after the day's stop
        # expires. Verified live 2026-11-06: SONACOMS-EQ 16 @873.5 was held in holdings
        # while positions() reported nothing for it.
        #
        # A FAILED holdings read must NOT be swallowed as "no holdings": doing that made
        # every delivery position vanish from this snapshot, and the bot read the
        # resulting empty list as an exit and acted on it (live 2026-11-10: SONACOMS
        # 16 @873.5 was booked as sold @821.1 while the shares were still held and the
        # protective GTT was still resting). Retry once, then raise — callers treat a
        # failed snapshot as an error and skip cleanup rather than wiping state.
        h = None
        for attempt in (1, 2):
            try:
                h = self.c.holdings()
                break
            except Exception as e:
                if attempt == 2:
                    raise RuntimeError(f"holdings() unavailable: {e}") from e
        h = self._require_ok_book(h, "holdings()")
        for x in (h.get("holdings") or []):
            qty = self._int(x.get("quantity")) or self._int(x.get("remainingQuantity")) or 0
            if qty <= 0:
                continue
            sym = self._sym(x.get("symbol"))
            if sym in seen:
                continue
            seen.add(sym)
            out.append({"symbol": sym, "qty": int(qty),
                        "avg": float(x.get("costPrice") or 0)})
        return out

    def open_orders(self, symbol=None, mine_only=False):
        out = []
        for o in self._orderbook():
            if self._int(o.get("status")) not in self.OPEN_STATUS:
                continue
            sym = self._sym(o.get("symbol"))
            if symbol is not None and sym != str(symbol).upper():
                continue
            mine = self._mine(o)
            if mine_only and not mine:
                continue
            out.append({"id": str(o.get("id")), "symbol": sym,
                        "side": "BUY" if self._int(o.get("side")) == 1 else "SELL",
                        "trigger": o.get("stopPrice"), "qty": o.get("qty"),
                        "mine": mine})
        return out

    def gtt_stops(self, symbol=None):
        """Resting GTT/OCO stops, normalised. A standing SL lives here, not in the
        orderbook, so both books must be read before claiming no stop exists."""
        fn = getattr(self.c, "gtt_orders", None)
        if fn is None:
            return []
        out = []
        for g in (fn() or []):
            if self._int(g.get("ord_status")) not in self.OPEN_STATUS:
                continue
            sym = self._sym(g.get("symbol"))
            if symbol is not None and sym != str(symbol).upper():
                continue
            out.append({"id": str(g.get("id")), "symbol": sym,
                        "side": "SELL" if self._int(g.get("tran_side")) == -1 else "BUY",
                        "qty": self._int(g.get("qty")) or 0,
                        "trigger": g.get("price_trigger"), "limit": g.get("price_limit")})
        return out

    def report(self):
        return {"mode": "LIVE", "realized_pnl": 0, "sell_wins": 0, "sell_losses": 0,
                "open_positions": self.positions(),
                "note": "live realized P&L: check Fyers tradebook"}
