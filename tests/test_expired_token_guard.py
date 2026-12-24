import sys
import types
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

import run
from broker import LiveBroker


class BookClient:
    def __init__(self, positions, holdings):
        self._positions = positions
        self._holdings = holdings

    def positions(self):
        return self._positions

    def holdings(self):
        return self._holdings


def broker_for(client, tmp_path):
    return LiveBroker(client, tag="cup", state_path=str(tmp_path / "live.json"))


def test_positions_auth_error_is_reported_as_auth_error(tmp_path):
    client = BookClient(
        {"s": "error", "code": -16, "message": "Token is Invalid or Expired"},
        {"s": "ok", "holdings": []},
    )

    with pytest.raises(RuntimeError, match=r"positions\(\).*Token is Invalid or Expired.*-16"):
        broker_for(client, tmp_path).positions()


def test_holdings_auth_error_is_reported_as_auth_error(tmp_path):
    client = BookClient(
        {"s": "ok", "netPositions": []},
        {"s": "error", "code": -16, "message": "Token is Invalid or Expired"},
    )

    with pytest.raises(RuntimeError, match=r"holdings\(\).*Token is Invalid or Expired.*-16"):
        broker_for(client, tmp_path).positions()


def test_loaded_token_session_expires_when_ist_day_changes():
    now = datetime(2026, 12, 24, 0, 0, tzinfo=ZoneInfo("Asia/Kolkata"))

    assert run._token_session_current("2026-12-24", now=now)
    assert not run._token_session_current("2026-12-23", now=now)


# ---------------------------------------------------------------------------
# Production path: run.main() with a client whose loaded token is from an
# earlier IST day. The runner must alert once and exit WITHOUT any account
# read (no broker.positions(), no broker.report()) on the way out.
# ---------------------------------------------------------------------------


class _FakeClient:
    def ltps(self, symbols):
        return {s: 100.0 for s in symbols}


class _FakeBroker:
    """Fails like a real broker when the token is dead — any account read in
    the stale-token path therefore blows the test up instead of passing by."""

    def __init__(self):
        self.report_calls = 0
        self.positions_calls = 0

    def positions(self):
        self.positions_calls += 1
        raise RuntimeError("positions() unavailable: Token is Invalid or Expired (code -16)")

    def report(self):
        self.report_calls += 1
        return {"mode": "PAPER", "realized_pnl": 0.0, "sell_wins": 0,
                "sell_losses": 0, "open_positions": self.positions()}


class _HealthyBroker(_FakeBroker):
    def positions(self):
        self.positions_calls += 1
        return []


class _FakeBot:
    def __init__(self, broker, *args, **kwargs):
        self.broker = broker
        self.cycle_calls = 0

    def cycle(self, allow_entries=True):
        self.cycle_calls += 1
        return {}, []


class _InterruptingBot(_FakeBot):
    def cycle(self, allow_entries=True):
        self.cycle_calls += 1
        raise KeyboardInterrupt


class _FakeNotify:
    def __init__(self):
        self.sent = []
        self.reports = []

    def send(self, text, silent=False):
        self.sent.append(text)

    def report(self, *args):
        self.reports.append(args)


def _install_main_harness(monkeypatch, *, loaded_date, broker, bot_cls):
    notify_mod = _FakeNotify()
    built = {}

    monkeypatch.setattr(run, "_acquire_single_instance", lambda *a, **k: None)
    monkeypatch.setattr(run, "load_env", lambda: {"MODE": "paper", "ALERTS": "true",
                                                 "POLL_SEC": "0"})
    for key in ("MODE", "ALERTS", "POLL_SEC", "NEAR_PCT", "MAX_POSITIONS",
                "CAPITAL_BUDGET", "ORDER_TAG", "ALLOW_T2T", "CONFIRM_LIVE",
                "MOMENTUM_WATCHLIST"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(run, "_ensure_fresh_token", lambda cfg: loaded_date)
    monkeypatch.setattr(run, "FyersClient", type("FC", (), {"from_files": staticmethod(_FakeClient)}))
    monkeypatch.setattr(run, "load_watchlist", lambda *a, **k: [])
    monkeypatch.setattr(run, "PaperBroker", lambda *a, **k: broker)
    monkeypatch.setattr(run, "Ledger", lambda *a, **k: None)
    monkeypatch.setattr(run, "Tracker", lambda *a, **k: None)

    def _bot(broker_arg, *a, **k):
        built["bot"] = bot_cls(broker_arg, *a, **k)
        return built["bot"]

    monkeypatch.setattr(run, "CupBot", _bot)
    monkeypatch.setattr(run, "notify", notify_mod)
    monkeypatch.setattr(run, "is_market_hours", lambda: True)
    monkeypatch.setattr(run, "is_entry_window", lambda: True)
    return notify_mod, built


def test_main_stale_loaded_token_alerts_once_and_skips_shutdown_report(monkeypatch, capsys):
    broker = _FakeBroker()
    notify_mod, built = _install_main_harness(
        monkeypatch, loaded_date="2000-01-01", broker=broker, bot_cls=_FakeBot)

    run.main()   # must return cleanly, not raise the broker's token error

    expiry = [m for m in notify_mod.sent if "expired at the IST day boundary" in m]
    assert len(expiry) == 1
    assert "stopping before account reads or orders" in expiry[0]
    assert broker.report_calls == 0
    assert broker.positions_calls == 0
    assert notify_mod.reports == []
    assert built["bot"].cycle_calls == 0
    assert "REPORT SKIPPED" in capsys.readouterr().out


def test_main_stale_loaded_token_skips_report_on_keyboard_interrupt_shutdown(monkeypatch):
    broker = _FakeBroker()
    notify_mod, _ = _install_main_harness(
        monkeypatch, loaded_date="2000-01-01", broker=broker, bot_cls=_FakeBot)

    # Interrupt the loop before the stale-token guard can return: the finally
    # block must still refuse to read the account with the dead token.
    monkeypatch.setattr(run, "is_market_hours", lambda: (_ for _ in ()).throw(KeyboardInterrupt))
    run.main()

    assert broker.report_calls == 0
    assert broker.positions_calls == 0
    assert notify_mod.reports == []


def test_main_current_loaded_token_reports_at_shutdown(monkeypatch):
    today = run.datetime.now(run.IST).strftime("%Y-%m-%d")
    broker = _HealthyBroker()
    notify_mod, built = _install_main_harness(
        monkeypatch, loaded_date=today, broker=broker, bot_cls=_InterruptingBot)

    run.main()

    assert built["bot"].cycle_calls == 1
    assert broker.report_calls == 1
    assert len(notify_mod.reports) == 1


def test_ensure_fresh_token_returns_date_after_totp_refresh_crosses_midnight(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "token.json").write_text('{"date": "2026-12-22"}', encoding="utf-8")

    fake_auth = types.ModuleType("auth")
    fake_auth.get_token_totp = lambda cfg: None
    monkeypatch.setitem(sys.modules, "auth", fake_auth)

    class FakeDatetime(datetime):
        _times = iter([
            datetime(2026, 12, 23, 23, 59, 59, tzinfo=ZoneInfo("Asia/Kolkata")),
            datetime(2026, 12, 24, 0, 0, 1, tzinfo=ZoneInfo("Asia/Kolkata")),
        ])

        @classmethod
        def now(cls, tz=None):
            return next(FakeDatetime._times)

    monkeypatch.setattr(run, "datetime", FakeDatetime)
    cfg = {"FYERS_ID": "X", "FYERS_TOTP_SECRET": "S", "FYERS_PIN": "1"}

    assert run._ensure_fresh_token(cfg) == "2026-12-24"
