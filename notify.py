"""
Telegram alerts for the lean bot. Creds from .env:
    TELEGRAM_BOT_TOKEN=...
    TELEGRAM_CHAT_ID=...
If not set, alerts just print to the console (no crash).
"""
import os
import requests
from fyers_client import load_env

_cfg = load_env()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", _cfg.get("TELEGRAM_BOT_TOKEN", ""))
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", _cfg.get("TELEGRAM_CHAT_ID", ""))


def send(text: str, silent: bool = False):
    if not BOT_TOKEN or not CHAT_ID:
        print(f"[telegram off] {text}")
        return
    try:
        requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML",
                  "disable_notification": silent},
            timeout=10,
        )
    except Exception as e:
        print(f"[telegram error] {e}")


# --- event helpers (mode tag makes it obvious paper vs live) ---
def funds_status(mode, snap, note=None):
    """Status + impact for a BLOCK: cash, cup exposure against the cap, what is missed.

    Owner rule 2026-11-05 — only sent while something is actually blocked. Deterministic
    wording, no model involved: the question at the end is the decision he owns.
    """
    def money(v):
        return "n/a" if v is None else f"₹{v:,.0f}"

    lines = [f"⛔ <b>[{mode}] action blocked</b>"]
    lines.append(f"Available: <b>{money(snap.get('available'))}</b>")
    if snap.get("budget"):
        lines.append(f"Cup deployed: {money(snap.get('deployed'))} of {money(snap.get('budget'))} "
                     f"(headroom {money(snap.get('headroom'))})")
    else:
        lines.append(f"Cup deployed: {money(snap.get('deployed'))} — no cap configured")
    if snap.get("armed"):
        lines.append("Armed: " + ", ".join(snap["armed"]))
    if snap.get("held"):
        lines.append("Holding: " + ", ".join(snap["held"]))

    blocks = snap.get("blocks") or {}
    missed, cash_short, budget_short = [], 0.0, 0.0
    for s, b in sorted(blocks.items()):
        if b.get("reason") == "budget":
            hr = b.get("headroom") or 0
            missed.append(f"{s} (needs {money(b.get('need'))}, cup headroom {money(hr)})")
            budget_short += max((b.get("need") or 0) - hr, 0.0)
        else:
            was = b.get("at_rejection")
            extra = f", cash was {money(was)} when refused" if was is not None else ""
            missed.append(f"{s} (needs {money(b.get('need'))}{extra})")
            cash_short += max((b.get("need") or 0) - (snap.get("available") or 0), 0.0)

    if missed:
        lines.append("Missed / not armed: " + "; ".join(missed))
    if cash_short:
        lines.append(f"Cash short by about <b>{money(cash_short)}</b>.")
    if budget_short:
        lines.append(f"Cup budget short by about <b>{money(budget_short)}</b> "
                     f"— add budget, or free it by letting a position exit.")
    if cash_short or budget_short:
        lines.append("It re-arms by itself once the gap is covered, or when the cup leaves its zone.")
    if note:
        lines.append(note)
    send("\n".join(lines))


def armed(mode, sym, ltp, trigger, qty):
    send(f"👀 <b>[{mode}] ARMED {sym}</b>\nLTP {ltp} → buy-stop @ {trigger} × {qty}")

def entry(mode, sym, price, qty, sl):
    send(f"🟢 <b>[{mode}] BUY FILLED {sym}</b>\n@ {price} × {qty}\nInitial SL {sl}")

def breakeven(mode, sym, sl):
    send(f"🟡 <b>[{mode}] BREAKEVEN {sym}</b>\nSL moved to {sl} — risk-free ✓")

def partial(mode, sym, qty, price, sl, keep):
    send(f"💰 <b>[{mode}] PARTIAL BOOK {sym}</b>\nSold {qty} @ {price}\nTrail SL {sl}, keeping {keep} 🚀")

def trail(mode, sym, sl, high):
    send(f"🔁 <b>[{mode}] TRAIL {sym}</b>\nSL → {sl} (high {high})", silent=True)

def exit_(mode, sym, price, qty, pnl):
    icon = "✅" if pnl >= 0 else "🔴"
    send(f"{icon} <b>[{mode}] EXIT {sym}</b>\n@ {price} × {qty}\nP&L {pnl:+.0f}")

def missed_entry(mode, sym, trigger, ltp, gap_pct=None, rim=None, qty=None, reason=None, day=None):
    gap_str = f" ({float(gap_pct):+.2f}%)" if gap_pct is not None else ""
    send(f"⏭️ <b>[{mode}] MISSED ENTRY {sym}</b>\n"
         f"Trigger {trigger} | LTP {ltp}{gap_str} — gapped past trigger, not chasing")

def error(mode, sym, msg):
    send(f"🚨 <b>[{mode}] CRITICAL {sym}</b>\n{msg}")

def report(mode, realized, wins, losses, open_positions):
    send(f"📊 <b>[{mode}] Session report</b>\nRealized P&L {realized:+.0f} | wins {wins} losses {losses}\n"
         f"Open positions: {len(open_positions)}")
