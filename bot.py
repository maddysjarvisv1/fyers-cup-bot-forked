"""
CupBot — the lean strategy: near-gate ENTRY + SL/trail EXIT, on any Broker.

Same logic runs in PAPER (PaperBroker) or LIVE (LiveBroker). The strategy never
knows which — it just calls the broker interface.

Run the built-in scripted demo (proves the full lifecycle + report, no market needed):
    python bot.py

=== MERGE NOTE (see docs/LIVE_MODE_DESIGN.md for the full write-up) ===
This file merges two independent fix efforts:
  1. broker.py / fyers_client.py fixes: real order-id validation, a working
     modify_order payload, IST timestamps + day-roll, orderbook caching.
  2. This file's reconciliation/crash-safety logic: originally written against
     the UNFIXED broker layer (github.com/.../fix/live-risk-flash-test), which
     is why it never trusted feed() and did everything via positions()-diffing.
Both halves are needed; neither alone is live-safe. See the design doc for why.
"""
import json
import os
import time
from dataclasses import asdict
from datetime import datetime, timezone, timedelta
import cup_sl_engine as sl
from broker import PaperBroker, align_tick

NEAR_PCT = 0.01   # arm a buy-stop only within 1% of the rim
# Rejected arm attempts allowed per symbol per day. A rejected placement leaves no
# trace in _in_flight/_traded_today, so without this cap the bot re-tries the same
# rejected buy-stop every cycle until the session ends (seen 2026-11-05: repeated
# -99 Margin Shortfall attempts). Owner instruction 2026-11-05: stop after 3, BUT a
# funds-blocked symbol must re-arm once the account can fund it again — so the cap is
# enforced only while the money that caused it is still missing (see _entry_one).
ARM_FAIL_LIMIT = 3
FUNDS_CACHE_SEC = 60   # available-balance lookups are cached this long (rate limits)
IST = timezone(timedelta(hours=5, minutes=30))   # India has no DST

# Number of consecutive cycles a position must be absent from positions()
# before it is treated as truly gone (guards against a transient empty
# snapshot from an API hiccup wiping state / faking an exit).
GONE_CONFIRM_CYCLES = 2


def _today():
    return datetime.now(IST).strftime("%Y-%m-%d")


def log(msg):
    print(msg, flush=True)


class LiveOrderError(Exception):
    """Raised when a live broker order operation fails outright (not the
    tolerable "already filled / not found" shape cancel() can return)."""


# --- cancel-result classification -------------------------------------------
# cancel() is deliberately best-effort at the fyers_client layer (it never
# raises — see fyers_client.cancel_order): a cancel racing against the order
# having just filled, or against it already being gone, is not our failure.
# Anything else must NOT be silently dropped, or a still-resting SELL-stop is
# forgotten and a later trigger turns it into an accidental short.
_CANCEL_TOLERABLE_MARKERS = (
    "not found", "no such", "does not exist", "not open",
    "already", "filled", "completed", "cancelled", "canceled",
)


def _cancel_ok(result, mode=None):
    if isinstance(result, dict):
        if str(result.get("s", "")).lower() == "ok":
            return True
        msg = str(result.get("message", "")).lower()
        return any(m in msg for m in _CANCEL_TOLERABLE_MARKERS)
    if result is None:
        # PaperBroker.cancel() returns None on success. A real LiveBroker
        # mutator always returns a dict or raises (see broker.py) — a None
        # in LIVE means an exception was swallowed somewhere and must be
        # treated as a failure, not silently accepted.
        return mode != "LIVE"
    return bool(result)


def _mutator_ok(result, mode):
    """True if a non-cancel mutator (modify_stop / market_sell / the atomic
    path of modify_stop_qty) succeeded. Same None-is-LIVE-failure reasoning
    as _cancel_ok above."""
    if result is None:
        return mode != "LIVE"
    if isinstance(result, dict):
        return str(result.get("s", "")).lower() == "ok"
    return bool(result)


class CupBot:
    def __init__(self, broker, price_source, watchlist, state_path="bot_state.json",
                 near_pct=NEAR_PCT, verbose=True, mode="PAPER", alerts=False, tag="cup",
                 max_positions=0, gone_confirm_cycles=GONE_CONFIRM_CYCLES,
                 adopt_watchlist_only=True, tracker=None, capital_budget=None,
                 ledger=None):
        self.broker = broker
        self.tag = tag                       # order tag / Algo-ID identifier
        self.price_source = price_source     # callable(symbols)->{SYM: ltp}
        self.watchlist = watchlist           # [{symbol, rim, trigger, qty}]
        self.near = near_pct
        self.state_path = state_path
        self.verbose = verbose
        self.mode = mode                     # "PAPER" | "LIVE" (for alert tags)
        self.alerts = alerts                 # send Telegram alerts?
        self.max_positions = int(max_positions or 0)      # 0 = unlimited
        self.gone_confirm_cycles = gone_confirm_cycles
        # Only ever adopt/protect positions whose symbol is on the watchlist (or
        # already ours), so the bot cannot slap a stop on stock bought by hand
        # in the same account.
        self.adopt_watchlist_only = bool(adopt_watchlist_only)
        if tracker is None and ledger is not None:
            from tracking import Tracker
            tracker = Tracker(ledger=ledger)
        self.tracker = tracker            # optional Tracking.Tracker -> ledger writes
        self.capital_budget = capital_budget  # ₹ cap on total deployed cup notional
        # symbol -> (trigger, qty) so we can price a candidate's notional
        self._wat = {str(w["symbol"]).upper(): (align_tick(float(w["trigger"])), int(w["qty"]))
                     for w in watchlist}
        # symbol -> full watchlist row; momentum rows carry stop/time_stop_days/valid_until
        self._rows = {str(w["symbol"]).upper(): w for w in watchlist}
        self.pos_state = {}                  # SYM -> {"state": {...}, "sell_stop_id": id}
        # Symbols whose entry buy-stop was placed this session but whose fill
        # has not yet produced a position. Intentionally NOT persisted — each
        # cycle it is reconciled from open_orders()/positions().
        self._in_flight = set()
        # Consecutive cycles each pos_state symbol has been absent from
        # positions(); in-memory only (a restart re-confirms, which is safe).
        self._gone_since = {}
        # Orphan stop ids whose cancel could not be confirmed (sym -> order_id).
        # Retained and retried; never silently forgotten.
        self._orphan_stops = {}
        self._warned_foreign = set()
        # Per-(day, symbol) dedupe for gap-up missed entries and already-traded symbols.
        self._missed_today = set()
        self._traded_today = set()
        # (day, SYM) -> rejected arm attempts today (see ARM_FAIL_LIMIT). Persisted
        # for the day so a same-day restart does not restart the hammering.
        self._arm_fails = {}
        # (day, SYM) -> available ₹ at that symbol's last rejected arm. The cap lifts
        # only when the account can fund the arm AND the balance moved past that number.
        self._arm_fail_avail = {}
        # (day, SYM) -> True while an attempt is running that was allowed by a funds
        # recovery. That attempt gets exactly one try: if it fails too, the symbol goes
        # straight back to the cap instead of getting a fresh 3 tries (no re-hammering).
        self._arm_lift_used = {}
        self._funds_cache = (0.0, None)   # (monotonic_ts, available ₹)
        # (day, SYM) -> {"since": wall-clock, "need": ₹, "headroom": ₹} for a cup that
        # wanted to enter but the ₹50k cup budget had no room. Owner 2026-11-05: do NOT
        # arm when the budget is spent — record it as MISSED and report it, deterministically.
        self._budget_missed = {}
        # (day, SYM) -> wall-clock time the funds block started (for repeat + ack logic).
        self._arm_fail_since = {}
        self.day = _today()
        self._last_clock_day = self.day
        if os.path.exists(state_path):
            blob = json.load(open(state_path))
            self.day = blob.pop("_day", self.day)
            missed_raw = blob.pop("_missed_today", [])
            traded_raw = blob.pop("_traded_today", [])
            fails_raw = blob.pop("_arm_fails_today", {})
            self.pos_state = blob
            if self.day == _today():
                self._missed_today = {(self.day, str(s).upper()) for s in missed_raw}
                self._traded_today = {(self.day, str(s).upper()) for s in traded_raw}
                self._arm_fails = {(self.day, str(s).upper()): int(n)
                                   for s, n in fails_raw.items()}
        if self.day != _today():
            # DAY-validity stops died at the close. Forget the ids; the exit-pass
            # self-heal (and, in LIVE, _reconcile_live) re-places them.
            for ps in self.pos_state.values():
                ps["sell_stop_id"] = None
            self._missed_today.clear()
            self._traded_today.clear()
            self._arm_fails.clear()
            self._arm_fail_avail.clear()
            self._arm_lift_used.clear()
            self._arm_fail_since.clear()
            self._budget_missed.clear()
            self.day = _today()
            self._last_clock_day = self.day
            log("  new trading day — stored stop ids cleared, stops will be re-placed")
        for s in self.pos_state:
            self._traded_today.add((self.day, str(s).upper()))
        if self.tracker is not None and getattr(self.tracker, "ledger", None) is not None:
            try:
                for row in self.tracker.ledger.missed_entries(day=self.day):
                    self._missed_today.add((self.day, str(row["symbol"]).upper()))
            except Exception:
                pass

    @property
    def ledger(self):
        return getattr(self.tracker, "ledger", None) if self.tracker is not None else None

    def _watch_syms(self):
        return {w["symbol"].upper() for w in self.watchlist}

    def _new_pos_state(self, sym, entry, qty):
        """Fresh PosState for a filled entry. Cup rows keep the engine default
        (SL = entry*(1-SL_PCT), 6% below entry). Momentum rows use the row's
        6%-below-entry stop (only if it sits below the fill, else the engine
        default) and its time-stop."""
        st = sl.PosState(entry=entry, qty_total=qty, qty_remaining=qty)
        w = self._rows.get(str(sym).upper()) or {}
        if w.get("kind") == "momentum":
            stop = float(w.get("stop") or 0)
            if 0 < stop < float(entry):
                st.sl = stop
            st.time_stop_days = int(w.get("time_stop_days") or 0)
            st.entry_day = self.day
        st.sl = align_tick(st.sl)
        return st

    def _managed(self):
        """Symbols this bot may adopt/protect: the watchlist, anything with a
        buy-stop in flight, anything already tracked, and anything the LEDGER still
        records as an open position. Everything else — stock bought by hand in the
        same account — is left alone.

        The ledger leg is what makes ownership survive a restart: in-memory state is
        rebuilt empty, so without it a position the bot opened is mistaken for
        hand-bought stock, dropped from state, and its protective stop is never
        re-placed (live 2026-11-06: SONACOMS-EQ 16 @873.5).
        """
        if not self.adopt_watchlist_only:
            return None   # sentinel: caller should treat every symbol as managed
        managed = self._watch_syms() | set(self._in_flight) | set(self.pos_state)
        led = self.ledger
        if led is not None:
            try:
                managed |= {str(s).upper() for s in led.open_symbols()}
            except Exception as e:
                log(f"  WARN  could not read open positions from the ledger: {e}")
        return managed

    def _existing_gtt_stop(self, sym, qty):
        """A resting SELL GTT on this symbol covering at least qty, or None.

        Adopting it is mandatory: placing a second stop on shares already covered by a
        live GTT means two sells can fire on the same quantity and oversell the account.
        """
        fn = getattr(self.broker, "gtt_stops", None)
        if fn is None:
            return None
        try:
            for g in fn(sym):
                if str(g.get("side", "")).upper() == "SELL" and int(g.get("qty") or 0) >= int(qty):
                    return g
        except Exception as e:
            log(f"  WARN  GTT book read failed for {sym}: {e}")
        return None

    def _mark_gtt(self, order_id):
        """Tell the broker an id is a GTT we adopted rather than placed.

        GTTs use their own modify/cancel endpoints (a GTT id is rejected with code=-51
        on the plain order endpoints). An adopted stop was never placed by this process,
        so without this the broker would route its modify to the wrong endpoint and the
        stop could never move.
        """
        fn = getattr(self.broker, "mark_gtt", None)
        if fn is None or not order_id:
            return
        try:
            fn(order_id)
        except Exception as e:
            log(f"  WARN  could not mark {order_id} as a GTT: {e}")

    def _alert(self, fn, *a, **k):
        if self.tracker is not None:
            self.tracker.on_alert(fn, *a, **k)
        if not self.alerts:
            return
        import notify
        if fn == "send":
            notify.send(*a, **k)
            return
        handler = getattr(notify, fn, None)
        if handler is not None:
            handler(self.mode, *a, **k)
        elif hasattr(notify, "send"):
            notify.send(f"[{self.mode}] {fn.upper()} " + " ".join(str(x) for x in a))

    def _save(self):
        blob = dict(self.pos_state)
        blob["_day"] = self.day
        missed_for_day = sorted(s for d, s in self._missed_today if d == self.day)
        if missed_for_day:
            blob["_missed_today"] = missed_for_day
        traded_for_day = sorted(s for d, s in self._traded_today if d == self.day)
        if traded_for_day:
            blob["_traded_today"] = traded_for_day
        fails_for_day = {s: n for (d, s), n in self._arm_fails.items()
                         if d == self.day and n}
        if fails_for_day:
            blob["_arm_fails_today"] = fails_for_day
        json.dump(blob, open(self.state_path, "w"), indent=2)
        self._mirror_positions_to_ledger()

    def _mirror_positions_to_ledger(self):
        """Record live positions + their stop ids in the ledger DB.

        bot_state_*.json is rebuilt from the broker on every run, and the stop ids were
        never persisted anywhere durable — so after a restart a position the bot opened
        looked abandoned and its stop was never re-placed. The ledger row is the durable
        record. Never fatal: a mirror failure must not stop the trading loop.
        """
        led = self.ledger
        if led is None:
            return
        try:
            for sym, ps in self.pos_state.items():
                st = ps.get("state") or {}
                led.save_position(sym, st.get("qty_remaining") or st.get("qty_total"),
                                  st.get("entry"), st.get("sl"), ps.get("sell_stop_id"))
            for sym in led.open_symbols():
                if sym not in self.pos_state:
                    led.clear_position(sym)
        except Exception as e:
            log(f"  WARN  ledger position mirror failed: {e}")

    def _syms(self):
        s = {w["symbol"] for w in self.watchlist}
        try:
            s |= {p["symbol"] for p in self.broker.positions()}
        except Exception as e:
            # A failed snapshot must not abort the cycle — the watchlist still needs
            # prices. _reconcile_live/_exit_pass handle the failure explicitly.
            log(f"  WARN  positions() unavailable for the price fetch: {e}")
        return list(s)

    def cycle(self, allow_entries=True):
        # Always persist (try/finally), so a live op that raises mid-cycle still
        # writes out any earlier successful mutation this cycle (prevents a
        # restart from duplicating or re-booking work already done).
        try:
            now_day = _today()
            if now_day != self._last_clock_day:
                for ps in self.pos_state.values():
                    # A DAY stop dies with the session, so its id is stale next morning.
                    # A GTT does NOT — it rests at the broker until cancelled or filled.
                    # Clearing a GTT's id made the bot forget a live stop, and with no id
                    # to cancel, the gone-position guard below could not fire (live
                    # 2026-11-10: SONACOMS 16 @873.5 was booked as sold @821.1 while its
                    # GTT stayed active and the shares were never sold).
                    if ps.get("stop_kind") != "gtt":
                        ps["sell_stop_id"] = None
                self._missed_today.clear()
                self._traded_today.clear()
                self._arm_fails.clear()
                self._arm_fail_avail.clear()
                self._arm_lift_used.clear()
                self._arm_fail_since.clear()
                self._budget_missed.clear()
                self.day = now_day
                self._last_clock_day = now_day
            prices = self.price_source(self._syms())
            fills = self.broker.feed(prices)          # accurate fill price, tag-based
            self._on_fills(fills)
            self._reconcile_live()                    # LIVE-only safety net (see broker.py)
            # Exit management (+ self-heal) runs BEFORE entry, so a later
            # entry-side failure can never starve exit protection for an
            # already-open position.
            self._exit_pass(prices)
            # Entry is isolated per symbol: a rejected buy-stop or broker error
            # alerts and is skipped, it does not abort the cycle after exits
            # have already run.
            if allow_entries:
                self._entry_pass_isolated(prices)
            elif self.verbose:
                log("  entry cutoff active — exits and stop healing still running")
            return prices, fills
        finally:
            self._save()

    # -- verified order placement: raises LiveOrderError on a confirmed failure.
    # fyers_client.py already raises FyersError on a rejected place_* and never
    # returns a falsy id — but a falsy id in LIVE with no exception (a swallowed
    # error somewhere in a broker double, or a future regression) must not be
    # silently accepted as success either, so it's checked explicitly here too.
    def _place_sell(self, sym, qty, trigger):
        """Place the protective SELL stop as a GTT so it survives the daily close.

        Was a DAY SL-M, which Fyers rejects for CNC and which expires at 15:30 — the
        position then sat naked until something re-placed it. A GTT persists.
        """
        trigger = align_tick(trigger)
        try:
            sid = self.broker.place_sell_stop_gtt(sym, qty, trigger, order_tag=self.tag)
        except Exception as e:
            raise LiveOrderError(f"place_sell_gtt failed for {sym}: {e}") from e
        if not sid and self.mode == "LIVE":
            raise LiveOrderError(f"place_sell_gtt for {sym} returned no order id")
        return sid

    def _place_buy(self, sym, qty, trigger):
        trigger = align_tick(trigger)
        try:
            sid = self.broker.place_buy_stop(sym, qty, trigger, order_tag=self.tag)
        except Exception as e:
            raise LiveOrderError(f"place_buy_stop failed for {sym}: {e}") from e
        if not sid and self.mode == "LIVE":
            raise LiveOrderError(f"place_buy_stop for {sym} returned no order id")
        return sid

    # -- best-effort cancel; True only when the stop is confirmed gone. A hard
    # failure is retained in _orphan_stops and alerted, never silently dropped
    # (a still-resting SELL-stop would open a short on a later trigger) --
    def _cancel_tolerant(self, order_id, sym):
        if not order_id:
            return True
        try:
            res = self.broker.cancel(order_id)
        except Exception as e:
            res = e
        if _cancel_ok(res, self.mode):
            self._orphan_stops.pop(sym, None)
            return True
        self._orphan_stops[sym] = order_id
        if self.verbose:
            log(f"  CANCEL {sym}: orphan stop {order_id} not cancelled ({res!r}) — retaining for retry")
        self._alert("error", sym, f"cancel failed for orphan stop {order_id}: {res!r}")
        return False

    def _mutate(self, fn, *a, **k):
        """Call a non-cancel mutator (modify_stop / market_sell / modify_stop_qty)
        and raise if its result doesn't indicate success — including a bare
        None in LIVE mode, which real broker.py never returns on success (see
        _mutator_ok): a swallowed exception must not be mistaken for success."""
        res = fn(*a, **k)
        if not _mutator_ok(res, self.mode):
            raise LiveOrderError(f"{fn.__name__} returned {res!r}")
        return res

    def _has_live_stop(self, sym, ps=None):
        """True when a protective SELL stop is resting for sym.

        TWO books must be checked. The orderbook holds the DAY-validity sell-stops the
        bot places; the GTT book holds standing stops (e.g. one adopted from the owner).
        Checking only the orderbook declares an adopted GTT missing, so the heal block
        re-places a duplicate stop every single cycle — which is both noise and a real
        oversell risk. Verified live 2026-11-06.
        """
        for o in self.broker.open_orders(sym):
            if o.get("side") == "SELL":
                return True
        if ps is not None and ps.get("stop_kind") == "gtt":
            fn = getattr(self.broker, "gtt_stops", None)
            if fn is not None:
                try:
                    sid = str(ps.get("sell_stop_id") or "")
                    for g in fn(sym):
                        if g.get("side") == "SELL" and (not sid or str(g.get("id")) == sid):
                            return True
                except Exception as e:
                    log(f"  WARN  GTT check failed for {sym}: {e}")
        return False

    # === LIVE-only safety net ================================================
    # broker.feed() is the primary source of ENTRY/STOP_EXIT events (accurate
    # fill price, from the orderbook). This is the secondary net: it diffs
    # positions() against pos_state every cycle, so a fill feed() missed (a tag
    # Fyers didn't echo, an orderbook row that aged out before we polled) is
    # still caught — a new position gets a stop, a position that's genuinely
    # gone gets cleaned up. It is also what makes it safe to persist an
    # SL-engine mutation before its broker call is confirmed (see _exit_pass):
    # any resulting drift between local qty_remaining and the broker's actual
    # qty is corrected here on the very next cycle.
    def _reconcile_live(self):
        if self.mode != "LIVE":
            return
        try:
            positions = self.broker.positions()
        except Exception as e:
            # A failed snapshot is an ERROR, not an empty list — never wipe
            # state or fire a fake EXIT on a network/timeout failure.
            if self.verbose:
                log(f"  LIVE positions() failed: {e} — skipping reconcile cleanup")
            self._alert("error", "ALL", f"positions() failed: {e}")
            return
        pos_by_sym = {p["symbol"]: p for p in positions}

        managed = self._managed()   # None => everything managed (guard disabled)

        # NEW POSITION -> ENTRY: create PosState + place the protective sell-stop
        for sym, p in pos_by_sym.items():
            if managed is not None and sym not in managed:
                if sym not in self._warned_foreign:
                    self._warned_foreign.add(sym)
                    log(f"  SKIP  {sym}: position not on the watchlist and not opened "
                        f"by this bot — left alone (no stop placed)")
                continue
            if sym in self.pos_state:
                self._reconcile_qty(sym, p)   # partial-fill / drift resync
                continue
            st = self._new_pos_state(sym, p["avg"], p["qty"])
            # A resting GTT that already covers this position IS its stop. Adopt it —
            # placing a second sell on the same shares would oversell if the level fires.
            gtt = self._existing_gtt_stop(sym, p["qty"])
            if gtt is not None:
                st.sl = float(gtt.get("trigger") or st.sl)
                self.pos_state[sym] = {"state": asdict(st),
                                       "sell_stop_id": str(gtt.get("id")),
                                       "stop_kind": "gtt"}
                self._mark_gtt(gtt.get("id"))
                log(f"  ADOPT {sym}: resting GTT {gtt.get('id')} @ {st.sl} already covers "
                    f"{p['qty']} — adopted as the stop, no duplicate placed")
                continue
            try:
                sid = self._place_sell(sym, p["qty"], st.sl)
            except LiveOrderError as e:
                log(f"  ERROR {sym}: could not place protective stop: {e}")
                self._alert("error", sym, f"STOP PLACEMENT FAILED: {e}")
                continue
            self.pos_state[sym] = {"state": asdict(st), "sell_stop_id": sid, "stop_kind": "gtt"}
            self._traded_today.add((self.day, sym.upper()))
            self._in_flight.discard(sym)
            self._save()   # persist immediately — a later failure in this loop can't lose it
            if self.verbose:
                log(f"  ENTRY {sym} reconciled @ {p['avg']} x{p['qty']} -> initial SL {st.sl} (stop {sid})")
            self._alert("entry", sym, p["avg"], p["qty"], st.sl)

        # POSITION GONE -> cleanup (never create a phantom sell-stop for it)
        for sym in list(self.pos_state):
            self._traded_today.add((self.day, sym.upper()))
            ps = self.pos_state.get(sym)
            if not ps:
                continue
            st = ps.get("state") or {}
            if st.get("qty_remaining", 0) <= 0 or sym in pos_by_sym:
                self._gone_since[sym] = 0
                continue
            # Require absence across gone_confirm_cycles: a transient empty
            # snapshot must not wipe state or fire a fake EXIT.
            cnt = self._gone_since.get(sym, 0) + 1
            self._gone_since[sym] = cnt
            if cnt < self.gone_confirm_cycles:
                continue
            # Confirm with a FRESH read before acting. positions() has been observed to
            # return a partial snapshot (a failed holdings() read used to drop every
            # delivery position), and acting on one cancels a live stop and books an exit
            # for shares that are still held (live 2026-11-10: SONACOMS 16 @873.5 booked
            # as sold @821.1 while the GTT was still resting and the shares were held).
            try:
                if sym in {p["symbol"] for p in self.broker.positions()}:
                    self._gone_since[sym] = 0
                    continue
            except Exception as e:
                log(f"  WARN  {sym}: confirmation read failed ({e}) — keeping the position")
                continue
            # A resting GTT that still covers this position is PROOF the stop has not
            # fired: shares cannot have been sold by a stop that is still live. So never
            # fabricate an exit while one rests — that is exactly how the live 2026-11-10
            # phantom exit orphaned SONACOMS 16 @873.5 (booked as sold @821.1 while its
            # GTT stayed active and the shares were still held). Keep the position,
            # re-adopt the GTT, and tell the owner; a human resolves a genuine mismatch.
            gtt = self._existing_gtt_stop(sym, st.get("qty_remaining", 0))
            if gtt is not None:
                ps["sell_stop_id"] = str(gtt.get("id"))
                ps["stop_kind"] = "gtt"
                self._mark_gtt(gtt.get("id"))
                st["sl"] = float(gtt.get("trigger") or st.get("sl", 0))
                self._save()
                if sym not in self._warned_foreign:
                    self._warned_foreign.add(sym)
                    log(f"  KEEP  {sym}: live GTT {gtt.get('id')} @ {gtt.get('trigger')} "
                        f"still rests — the stop has not fired, so this is not an exit; "
                        f"kept and re-adopted")
                    self._alert("error", sym,
                                f"missing from the broker snapshot but GTT "
                                f"{gtt.get('id')} still rests — kept, not exited")
                continue
            order_id = ps.get("sell_stop_id") or self._orphan_stops.get(sym)
            if order_id and not self._cancel_tolerant(order_id, sym):
                ps["sell_stop_id"] = order_id
                self._save()
                continue   # keep the position; do NOT fire a fake EXIT
            entry = st.get("entry", 0.0)
            qty = st.get("qty_remaining", st.get("qty_total", 0))
            exit_px = st.get("sl", entry)
            pnl = (exit_px - entry) * qty
            if self.verbose:
                log(f"  EXIT  {sym} reconciled gone @ {exit_px} x{qty}")
            self._alert("exit_", sym, exit_px, qty, pnl)
            self.pos_state.pop(sym, None)
            self._in_flight.discard(sym)
            self._gone_since.pop(sym, None)
            self._save()

    def _reconcile_qty(self, sym, p):
        """Repair partial-fill / drift: if the broker's net qty no longer
        matches qty_remaining, resync and re-protect at the correct qty.
        Never stack a second stop on the old one — shrink/replace via
        modify_stop_qty (atomic-with-fallback; see broker.py), which itself
        refuses to place a second stop if a cancel can't be confirmed."""
        ps = self.pos_state.get(sym)
        if not ps:
            return
        st = sl.PosState(**ps["state"])
        if p["qty"] == st.qty_remaining:
            return
        old_qty = st.qty_remaining
        st.qty_remaining = int(p["qty"])
        if st.qty_remaining > st.qty_total:
            st.qty_total = st.qty_remaining
        st.sl = align_tick(st.sl)
        ps["state"] = asdict(st)
        self._save()   # resynced qty persisted first — a failure below can't lose it
        old_id = ps.get("sell_stop_id")
        if not old_id:
            # no resting stop to resize — the exit-pass self-heal will place one
            if self.verbose:
                log(f"  SYNC  {sym} qty drift {old_qty}->{st.qty_remaining}: no stop to resize")
            return
        try:
            res = self._mutate(self.broker.modify_stop_qty, old_id, st.qty_remaining, st.sl,
                                symbol=sym, order_tag=self.tag)
        except Exception as e:
            self._orphan_stops[sym] = old_id
            ps["sell_stop_id"] = None
            self._save()
            log(f"  SYNC  {sym} qty drift -> {st.qty_remaining}: stop resize failed ({e}) "
                f"— deferring to self-heal")
            self._alert("error", sym, f"qty-drift stop resize failed: {e}")
            return
        if isinstance(res, dict) and res.get("id"):
            ps["sell_stop_id"] = str(res["id"])
        self._orphan_stops.pop(sym, None)
        self._save()
        if self.verbose:
            log(f"  SYNC  {sym} qty drift -> {st.qty_remaining} (stop {ps['sell_stop_id']})")

    # -- entry -----------------------------------------------------------------
    def _entry_have(self):
        have = {p["symbol"] for p in self.broker.positions()}
        orders = self.broker.open_orders()
        have |= {o["symbol"] for o in orders}
        # _in_flight is intentionally not persisted; clear any symbol whose
        # buy-stop is no longer an open order AND produced no position (it was
        # cancelled/rejected/expired) so it can re-arm.
        for sym in list(self._in_flight):
            if sym not in have:
                self._in_flight.discard(sym)
        # Re-adopt OUR OWN resting entry buy-stops. _in_flight is not persisted, so after
        # any restart a live buy-stop placed before it would be invisible to
        # _deployed_notional() — and the ₹50k cup cap would under-count real exposure.
        # Sell stops are excluded: they belong to positions that are already counted.
        for o in orders:
            if o.get("mine") and str(o.get("side", "")).upper() == "BUY":
                self._in_flight.add(o["symbol"])
        return have

    def _available_funds(self, force=False):
        """Available ₹ from the live broker, or None when unknown (paper / API error).

        Cached for FUNDS_CACHE_SEC so a symbol sitting at the arm-fail cap cannot turn
        the entry scan into a funds-API hammer. force=True bypasses the cache.
        """
        now = time.monotonic()
        ts, val = self._funds_cache
        if not force and now - ts < FUNDS_CACHE_SEC:
            return val
        c = getattr(self.broker, "c", None)
        val = None
        if c is not None:
            try:
                for r in (c.funds().get("fund_limit") or []):
                    if r.get("title") == "Available Balance":
                        val = float(r.get("equityAmount") or 0)
                        break
            except Exception:
                val = None
        self._funds_cache = (now, val)
        return val

    ACK_PATH = "blocked_ack.txt"   # owner acknowledgement for the current block(s)

    def _ack_ts(self):
        """Wall-clock time of the owner's last acknowledgement (0.0 when never acked).

        Owner rule 2026-11-05: the 2-minute repeat runs until the block is FIXED or he
        ACKNOWLEDGES it. Writing this file is the acknowledgement — plain logic, no AI.
        """
        try:
            with open(self.ACK_PATH) as f:
                return float((f.read() or "0").strip() or 0)
        except Exception:
            return 0.0

    def acknowledge_blocks(self):
        """Acknowledge every block that exists right now, so they stop repeating."""
        with open(self.ACK_PATH, "w") as f:
            f.write(repr(time.time()))
        return self._ack_ts()

    def has_open_blocks(self):
        """Cheap 'is anything blocked?' check — no broker calls, no prices.

        Used by run.py so the loop only asks for a funds snapshot (an API call) while
        there is genuinely something to report.
        """
        ack = self._ack_ts()
        for (d, s), n in self._arm_fails.items():
            if d == self.day and n >= ARM_FAIL_LIMIT:
                if not (0.0 < self._arm_fail_since.get((d, s), 0.0) <= ack):
                    return True
        for (d, s), b in self._budget_missed.items():
            if d == self.day and not (0.0 < (b.get("since") or 0.0) <= ack):
                return True
        return False

    def funds_snapshot(self):
        """Status + impact for the Telegram report.

        'blocks' holds ONLY unresolved, unacknowledged blocks. Empty dict == nothing worth
        telling the owner, which is what keeps the channel quiet when everything is fine.
        """
        avail = self._available_funds()
        deployed = self._deployed_notional()
        budget = self.capital_budget
        ack = self._ack_ts()
        blocks = {}
        for w in self.watchlist:
            s = str(w["symbol"]).upper()
            need = align_tick(float(w["trigger"])) * int(w["qty"])
            key = (self.day, s)
            if self._arm_fails.get(key, 0) >= ARM_FAIL_LIMIT:
                blocks[s] = {"reason": "funds", "need": need,
                             "at_rejection": self._arm_fail_avail.get(key),
                             "since": self._arm_fail_since.get(key, 0.0)}
            elif key in self._budget_missed:
                b = self._budget_missed[key]
                blocks[s] = {"reason": "budget", "need": need,
                             "headroom": b.get("headroom"),
                             "since": b.get("since", 0.0)}
        for b in blocks.values():
            b["acknowledged"] = 0.0 < (b.get("since") or 0.0) <= ack
        return {
            "available": avail,
            "deployed": deployed,
            "budget": budget,
            "headroom": (budget - deployed) if budget else None,
            "armed": sorted(self._in_flight),
            "blocks": {s: b for s, b in blocks.items() if not b["acknowledged"]},
            "all_blocks": blocks,
            "held": sorted(self.pos_state),
        }

    def _deployed_notional(self):
        """₹ of cup notional currently committed (filled positions + armed buy-stops).
        Only counts watchlist-symbol exposure (the ₹50k cup budget); unrelated
        account positions (e.g. a NIFTY F&O) are not charged to it."""
        wat = self._watch_syms()
        d = sum(float(p.get("avg", 0)) * int(p.get("qty", 0))
                for p in self.broker.positions() if p.get("symbol") in wat)
        d += sum(self._wat.get(s, (0, 0))[0] * self._wat.get(s, (0, 0))[1]
                 for s in self._in_flight)
        return d

    def _record_missed_entry(self, sym, trig, rim, qty, ltp, reason="gapped_up_past_trigger"):
        sym = str(sym).upper()
        key = (self.day, sym)
        if key in self._missed_today:
            return
        self._missed_today.add(key)
        if self.tracker is not None and getattr(self.tracker, "ledger", None) is not None:
            if self.tracker.ledger.has_missed_entry(sym, day=self.day):
                return
        gap_pct = round((float(ltp) - float(trig)) / float(trig) * 100.0, 4) if trig else 0.0
        if self.verbose:
            log(f"  MISS  {sym}: ltp {ltp} >= trigger {trig} ({gap_pct:+.2f}%) — {reason}, not chasing")
        self._alert("missed_entry", sym, trig, float(ltp), gap_pct, rim, qty, reason, self.day)

    def _entry_one(self, w, have, prices):
        sym, rim, trig, qty = w["symbol"], float(w["rim"]), align_tick(float(w["trigger"])), int(w["qty"])
        sym_u = sym.upper()
        if sym in have or sym in self.pos_state or sym in self._in_flight:
            return
        if (self.day, sym_u) in self._missed_today or (self.day, sym_u) in self._traded_today:
            return
        if self._arm_fails.get((self.day, sym_u), 0) >= ARM_FAIL_LIMIT:
            # Blocked for the day — but only while the constraint that caused it holds.
            # Owner rule 2026-11-05: if the account can now fund this arm AND the balance
            # has moved past the level at the last rejection, lift the cap and retry.
            need = align_tick(float(w["trigger"])) * int(w["qty"])
            avail = self._available_funds()
            was = self._arm_fail_avail.get((self.day, sym_u))
            if avail is None or avail < need or (was is not None and avail <= was):
                return
            log(f"  ARM   {sym}: funds recovered (now ₹{avail:,.2f}, need ₹{need:,.2f}, "
                f"was ₹{was:,.2f} at the last rejection) — retry allowed")
            self._arm_fails.pop((self.day, sym_u), None)
            self._arm_lift_used[(self.day, sym_u)] = True
        if w.get("valid_until") and str(w["valid_until"]) < self.day:
            return   # momentum row expired: a breakout level is only good for its next session
        ltp = prices.get(sym)
        if ltp is None:
            return
        if ltp >= trig:
            self._record_missed_entry(sym_u, trig, rim, qty, float(ltp))
            return
        if ltp < rim * (1 - self.near):
            return
        if self.capital_budget:
            key_cap = (self.day, sym_u)
            headroom = self.capital_budget - self._deployed_notional()
            if trig * qty > headroom:
                # Budget is spent: no arm. Record it as a MISS (owner rule 2026-11-05) so
                # the report can say which trades were missed and whether funding is short.
                if key_cap not in self._budget_missed:
                    self._budget_missed[key_cap] = {"since": time.time(), "need": trig * qty,
                                                    "headroom": max(headroom, 0.0)}
                    log(f"  CAP   {sym}: needs ₹{trig*qty:,.0f}, headroom ₹{max(headroom,0):,.0f} "
                        f"— MISSED (budget spent, not armed)")
                    self._alert("error", sym,
                                f"MISSED — budget ₹{self.capital_budget:,.0f} spent: needs "
                                f"₹{trig*qty:,.0f}, only ₹{max(headroom,0):,.0f} left. No arm.")
                return
            # Budget has room again (a position exited): clear the miss so it can arm.
            self._budget_missed.pop(key_cap, None)
        try:
            sid = self._place_buy(sym, qty, trig)
        except LiveOrderError as e:
            # A failed arm must not block the symbol, nor fire a false ARMED alert.
            # Count it: a rejection leaves no other trace, so without the count the
            # scan re-tries the identical order every cycle (ARM_FAIL_LIMIT caps it).
            key = (self.day, sym_u)
            # Remember the balance at the moment of refusal: the cap only lifts when the
            # account can fund the arm AND the balance has moved past this number.
            self._arm_fail_avail[key] = self._available_funds(force=True)
            if self._arm_lift_used.pop(key, False):
                # It already had its one post-recovery try — capped again, no re-hammering.
                self._arm_fails[key] = ARM_FAIL_LIMIT
                log(f"  ARM   {sym}: rejected again after the funds-recovery retry — capped "
                    f"until the balance moves past ₹{self._arm_fail_avail[key]:,.2f}")
                self._alert("error", sym, "rejected after funds recovery — capped until the balance changes")
            else:
                n = self._arm_fails.get(key, 0) + 1
                self._arm_fails[key] = n
                log(f"  ARM   {sym}: buy-stop rejected ({n}/{ARM_FAIL_LIMIT}): {e}")
                self._alert("error", sym, f"buy-stop rejected: {e}")
                if n >= ARM_FAIL_LIMIT:
                    self._arm_fail_since[key] = time.time()
                    log(f"  ARM   {sym}: {n} rejections — limit reached, no further attempts today")
                    self._alert("error", sym, f"{n} arm rejections — giving up for today")
            return
        self._in_flight.add(sym)
        self._arm_lift_used.pop((self.day, sym_u), None)
        if self.verbose:
            log(f"  ARM   {sym}: ltp {ltp} within 1% of rim {rim} -> buy-stop @ {trig} x{qty}")
        self._alert("armed", sym, ltp, trig, qty)

    def _entry_pass_isolated(self, prices):
        if self.max_positions:
            committed = len(set(self.pos_state) | self._in_flight)
            if committed >= self.max_positions:
                if self.verbose:
                    log(f"  cap reached ({committed}/{self.max_positions}) — no new arms")
                return
        try:
            have = self._entry_have()
        except Exception as e:
            if self.verbose:
                log(f"  ENTRY scan failed: {e} — skipping entries this cycle")
            self._alert("error", "ALL", f"entry scan failed: {e}")
            return
        for w in self.watchlist:
            try:
                self._entry_one(w, have, prices)
            except Exception as e:
                sym = w.get("symbol", "?")
                if self.verbose:
                    log(f"  ENTRY {sym} failed: {e} — continuing (exits already ran)")
                self._alert("error", sym, f"entry failed: {e}")

    # -- react to broker.feed() fills: entry -> start SL mgmt; exit -> cleanup --
    def _on_fills(self, fills):
        for f in fills:
            sym = f["symbol"]
            self._traded_today.add((self.day, sym.upper()))
            if f["reason"] == "ENTRY":
                if sym in self.pos_state:
                    continue   # already reconciled (e.g. by _reconcile_live) — no duplicate
                st = self._new_pos_state(sym, f["price"], f["qty"])
                try:
                    sid = self._place_sell(sym, f["qty"], st.sl)
                except LiveOrderError as e:
                    log(f"  ERROR {sym}: entry filled but stop placement failed: {e}")
                    self._alert("error", sym, f"STOP PLACEMENT FAILED after fill: {e}")
                    # leave it out of pos_state; _reconcile_live's next pass will
                    # see the live position and retry the adoption
                    continue
                self.pos_state[sym] = {"state": asdict(st), "sell_stop_id": sid, "stop_kind": "gtt"}
                self._in_flight.discard(sym)
                self._save()
                if self.verbose:
                    log(f"  ENTRY {sym} filled @ {f['price']} x{f['qty']}  -> initial SL {st.sl} (stop {sid})")
                self._alert("entry", sym, f["price"], f["qty"], st.sl)
            elif f["reason"] == "STOP_EXIT":
                entry = (self.pos_state.get(sym, {}).get("state") or {}).get("entry", f["price"])
                pnl = (f["price"] - entry) * f["qty"]
                if self.verbose:
                    log(f"  EXIT  {sym} stop hit @ {f['price']} x{f['qty']}")
                self._alert("exit_", sym, f["price"], f["qty"], pnl)
                self.pos_state.pop(sym, None)
                self._in_flight.discard(sym)
                self._gone_since.pop(sym, None)
                self._save()

    # -- exit mgmt: run SL engine, trail the resting sell-stop, book partials --
    def _exit_pass(self, prices):
        try:
            positions = self.broker.positions()
        except Exception as e:
            # Never let a failed snapshot starve exit management silently: alert and
            # skip this pass rather than iterating an empty list as if flat.
            log(f"  WARN  exit pass skipped: positions() unavailable: {e}")
            self._alert("error", "ALL", f"exit pass: positions() failed: {e}")
            return
        for pos in positions:
            sym = pos["symbol"]
            ps = self.pos_state.get(sym)
            ltp = prices.get(sym)
            if not ps or ltp is None:
                continue
            # Self-heal the broker's GTT bookkeeping: a stop adopted before the routing
            # existed (or restored from disk) is not recorded as a GTT, and would be
            # modified through the plain order endpoint, which Fyers rejects with -51.
            if ps.get("stop_kind") == "gtt" and ps.get("sell_stop_id"):
                self._mark_gtt(ps["sell_stop_id"])
            self._traded_today.add((self.day, sym.upper()))

            # Detect a stop that vanished WITHOUT a qty change we'd otherwise
            # catch: a manual/exchange cancel, a DAY-validity expiry, or a
            # rejection we didn't see the response for. _reconcile_live's
            # qty-drift check (LIVE-only) can't see this — qty is unchanged,
            # only the resting order is gone — so this check runs in every
            # mode. Treat it exactly like "sell_stop_id was never set": the
            # self-heal block right below re-places it this same cycle.
            if ps.get("sell_stop_id") and not self._has_live_stop(sym, ps):
                if self.verbose:
                    log(f"  HEAL  {sym}: recorded stop {ps['sell_stop_id']} no longer resting — will re-arm")
                ps["sell_stop_id"] = None

            # Self-heal: if a managed position has no live sell-stop resting (a
            # resize/replace failed earlier, the exchange expired a DAY-
            # validity stop overnight, or the check just above caught a stop
            # that silently vanished), re-place it so the position is never
            # left naked longer than one cycle.
            #
            # Skip it, though, when ltp has already breached the recorded SL
            # this same cycle: re-arming a stop AT a price the market has
            # already passed is at best a no-op and at worst a broker
            # rejection (stop price behind the market). Leaving sell_stop_id
            # unset here falls through to the "exits" branch below, which
            # market-sells at the CURRENT ltp instead of a stale trigger.
            if not ps.get("sell_stop_id") and ltp > ps["state"].get("sl", 0):
                # A resting GTT may already cover this position (adopted earlier, or the
                # owner's own). Re-adopt it instead of placing a duplicate sell.
                gtt = self._existing_gtt_stop(sym, ps["state"].get("qty_remaining") or 0)
                if gtt is not None:
                    ps["sell_stop_id"] = str(gtt.get("id"))
                    ps["stop_kind"] = "gtt"
                    self._mark_gtt(gtt.get("id"))
                    if gtt.get("trigger"):
                        ps["state"]["sl"] = float(gtt["trigger"])
                    log(f"  ADOPT {sym}: resting GTT {gtt.get('id')} re-adopted as the stop "
                        f"@ {ps['state']['sl']} — no duplicate placed")
                    continue
                orphan = self._orphan_stops.get(sym)
                if orphan and not self._cancel_tolerant(orphan, sym):
                    if self.verbose:
                        log(f"  HEAL  {sym}: old stop {orphan} not confirmed cancelled — deferring re-place")
                    continue
                st0 = sl.PosState(**ps["state"])
                st0.sl = align_tick(st0.sl)
                try:
                    sid = self._place_sell(sym, st0.qty_remaining, st0.sl)
                except LiveOrderError as e:
                    log(f"  ERROR {sym}: stop re-placement failed: {e}")
                    self._alert("error", sym, f"UNPROTECTED — stop re-place failed: {e}")
                    continue
                ps["sell_stop_id"] = sid
                ps["stop_kind"] = "gtt"
                self._save()
                if self.verbose:
                    log(f"  HEAL  {sym}: re-placed missing sell-stop {sid} @ {st0.sl} x{st0.qty_remaining}")
                self._alert("error", sym, "re-placed missing protective sell-stop")

            st = sl.PosState(**ps["state"])
            prev_sl, prev_phase = st.sl, st.phase
            prev_state = dict(ps["state"])
            st, actions = sl.step(st, ltp, today=self.day)
            if st.sl != prev_sl:
                st.sl = align_tick(st.sl)

            # --- momentum time-stop -------------------------------------------------
            # The resting SELL stop sits BELOW ltp and will never fill on its own:
            # cancel it (confirmed) first, then sell at market. Never sell while the old
            # stop may still be resting (double-sell / short risk).
            time_exits = [a for a in actions if a[0] == "time_exit"]
            if time_exits:
                qty = int(time_exits[0][1]) or int(pos.get("qty") or 0)
                old_id = ps.get("sell_stop_id") or self._orphan_stops.get(sym)
                if old_id and not self._cancel_tolerant(old_id, sym):
                    log(f"  TIME  {sym}: stop {old_id} not confirmed cancelled — not selling this cycle")
                    continue
                ps["sell_stop_id"] = None
                self._save()
                try:
                    self._mutate(self.broker.market_sell, sym, qty, ltp, order_tag=self.tag)
                except Exception as e:
                    # stop is gone and the sell failed: the HEAL block re-places the stop next cycle
                    log(f"  ERROR {sym}: time-stop market-sell failed: {e} — stop self-heals next cycle")
                    self._alert("error", sym, f"TIME-STOP SELL FAILED: {e}")
                    continue
                if self.verbose:
                    log(f"  TIME  {sym}: {st.time_stop_days} sessions without breakeven — sold {qty} @ {ltp}")
                self._alert("exit_", sym, ltp, qty, (ltp - st.entry) * qty)
                self.pos_state.pop(sym, None)
                self._gone_since.pop(sym, None)
                self._save()
                continue

            # --- engine says the stop level was breached -----------------------------
            exits = [a for a in actions if a[0] == "exit"]
            if exits:
                qty = int(exits[0][1]) or int(pos.get("qty") or 0)
                if self._has_live_stop(sym):
                    # the broker's resting stop will fill on its own; feed() (or
                    # _reconcile_live) reports it next cycle. Don't fake an exit.
                    log(f"  SL touched {sym} @ {ltp} — broker stop resting, awaiting fill")
                    continue
                log(f"  FALLBACK EXIT {sym}: no resting stop, selling {qty} at market")
                try:
                    self._mutate(self.broker.market_sell, sym, qty, ltp, order_tag=self.tag)
                except Exception as e:
                    log(f"  ERROR {sym}: fallback exit failed: {e}")
                    self._alert("error", sym, f"EXIT FAILED: {e}")
                    continue
                pnl = (ltp - st.entry) * qty
                self._alert("exit_", sym, ltp, qty, pnl)
                self.pos_state.pop(sym, None)
                self._gone_since.pop(sym, None)
                self._save()
                continue

            # --- partial book at +20% -------------------------------------------------
            booked = [a for a in actions if a[0] == "book_partial"]
            if booked:
                q, px = int(booked[0][1]), booked[0][2]
                keep = int(st.qty_remaining)
                st.sl = align_tick(st.sl)
                # Persist the engine's mutation before the broker call. This is
                # safe ONLY because _reconcile_live's qty-drift resync (LIVE) will
                # correct any mismatch against the broker's real position on the
                # very next cycle if the broker call below fails partway.
                ps["state"] = asdict(st)
                self._save()
                try:
                    res = self._mutate(self.broker.modify_stop_qty, ps["sell_stop_id"], keep, st.sl,
                                       symbol=sym, order_tag=self.tag)
                except Exception as e:
                    # Nothing changed at the broker (modify_stop_qty only mutates
                    # after a confirmed cancel on its fallback path) — the OLD
                    # stop is still resting at the OLD (full) qty, which still
                    # matches the OLD (unsold) holding. Abort the sell this cycle;
                    # LIVE's qty-drift resync will reconcile state either way.
                    log(f"  ERROR {sym}: partial-book stop resize failed: {e} — not selling this cycle")
                    self._alert("error", sym, f"PARTIAL BOOK STOP RESIZE FAILED: {e}")
                    ps["state"] = prev_state
                    self._save()
                    continue
                if isinstance(res, dict) and res.get("id"):
                    ps["sell_stop_id"] = str(res["id"])
                try:
                    self._mutate(self.broker.market_sell, sym, q, px, order_tag=self.tag)
                except Exception as e:
                    # Stop is already resized to `keep` — the booked qty is
                    # briefly unprotected (documented tradeoff; see design doc)
                    # until this retries. Do NOT restore the old stop size: the
                    # position truly is down to `keep` in intent, and LIVE's
                    # qty-drift resync will confirm/correct against the broker.
                    log(f"  ERROR {sym}: partial-book market-sell failed: {e} — will retry")
                    self._alert("error", sym, f"PARTIAL BOOK SELL FAILED (stop already resized): {e}")
                    self._save()
                    continue
                self._save()
                if self.verbose:
                    log(f"  BOOK  {sym} +20%: sold {q} @ {px}; trail SL -> {st.sl}, keep {keep}")
                self._alert("partial", sym, q, px, st.sl, keep)

            # --- breakeven / trail ----------------------------------------------------
            elif st.sl != prev_sl and ps.get("sell_stop_id"):
                st.sl = align_tick(st.sl)
                try:
                    self._mutate(self.broker.modify_stop, ps["sell_stop_id"], st.sl,
                                 st.qty_remaining)
                except Exception as e:
                    # Alert BEFORE the state marks the stop missing — this is the
                    # gap the original flash-test branch had: a modify failure
                    # here used to raise straight to run.py's bare print with no
                    # Telegram ping, so a broken trail would fail completely
                    # silently in production.
                    log(f"  ERROR {sym}: SL modify failed: {e} — will re-place next cycle")
                    self._alert("error", sym, f"SL MODIFY FAILED (will self-heal next cycle): {e}")
                    ps["sell_stop_id"] = None
                    self._save()
                else:
                    if self.verbose:
                        label = "breakeven" if prev_phase == "ACTIVE" else "trail"
                        log(f"  SL    {sym} {label}: SL {prev_sl} -> {st.sl} (high {st.highest})")
                    if prev_phase == "ACTIVE":
                        self._alert("breakeven", sym, st.sl)
                    else:
                        self._alert("trail", sym, st.sl, st.highest)

            ps["state"] = asdict(st)
            self._save()


# ---------------------------------------------------------------------------
# Scripted price source — advances one tick per call. For the demo/report.
# ---------------------------------------------------------------------------
class ScriptedFeed:
    def __init__(self, paths):
        self.paths = {k.upper(): list(v) for k, v in paths.items()}
        self.i = 0

    def __call__(self, symbols):
        out = {}
        for s in self.paths:
            seq = self.paths[s]
            out[s] = float(seq[min(self.i, len(seq) - 1)])
        self.i += 1
        return out

    def ticks(self):
        return max(len(v) for v in self.paths.values())


def _demo():
    # Two names: WINNER runs the full lifecycle; LOSER stops out at -6%.
    watchlist = [
        {"symbol": "WINNER", "rim": 100, "trigger": 104, "qty": 100},
        {"symbol": "LOSER",  "rim": 200, "trigger": 208, "qty": 50},
    ]
    feed = ScriptedFeed({
        # WINNER: near rim -> breakout -> +10% (BE) -> +20% (book half) -> +25% -> pullback -> trail-exit
        "WINNER": [99, 101, 104, 108, 114.4, 120, 124.8, 130, 128, 122, 116, 112, 110],
        # LOSER: near rim -> breakout -> immediately fades to -6% stop
        "LOSER":  [199, 205, 208, 206, 202, 198, 195, 195, 195, 195, 195, 195, 195],
    })
    broker = PaperBroker(state_path="paper_state.json", reset=True)
    bot = CupBot(broker, feed, watchlist, state_path="bot_state.json")

    log("=== PAPER-MODE SCRIPTED LIFECYCLE TEST ===")
    log("WINNER rim 100 / trig 104 / 100sh   |   LOSER rim 200 / trig 208 / 50sh\n")
    for _ in range(feed.ticks() + 1):
        prices, _ = bot.cycle()
        log(f"tick px: WINNER {prices.get('WINNER')}  LOSER {prices.get('LOSER')}")

    log("\n" + "=" * 60)
    log("FINAL REPORT")
    log("=" * 60)
    r = broker.report()
    log(f"mode {r['mode']} | start Rs {r['start_capital']:,} | realized P&L Rs {r['realized_pnl']:,} "
        f"| sell wins {r['sell_wins']} losses {r['sell_losses']}")
    log("\nTrade log:")
    for t in r["trades"]:
        log(f"  {t['t']}  {t['side']:4} {t['symbol']:7} {t['qty']:>4} @ {t['price']:>8}  "
            f"{t['reason']:10} pnl {t['pnl']:>8}")
    log(f"\nopen positions: {r['open_positions']}")


if __name__ == "__main__":
    _demo()
