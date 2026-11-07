# Fyers Desk — FROZEN REQUIREMENTS (draft for owner sign-off)

Status: **FROZEN v1, pending owner sign-off.** Written 2026-11-06 ~17:30 IST while the owner
sleeps. Source of truth for the build. Changes after freeze need an owner decision recorded in
`brain.db`, not an edit here.

Produced with the EGM design procedure (frame → concept → draft → review). **Note:** the EGM
plugin (`/egm:` commands) is not installed on this box, so the procedure was followed manually
against `egm-design-workflow`; if EGM is installed later this document is the review input.

---

## 1. The goal in plain English

The owner runs a cup-and-handle breakout strategy on Fyers through a small Python bot. Today he
cannot see or control it without asking Jarvis. He wants **one web page he logs into himself**
that shows what the bot sees, what it did, what it is about to do, and what it is worth — plus a
**paper/live switch** so anything untested runs on simulated money.

He must be able to, without messaging Jarvis:
log in · see positions and whether each is protected · see the scanner's "ready for cup" list ·
add a cup he spotted himself · manage orders · see risk and capital with the arithmetic ·
see account statistics · connect Fyers each trading morning.

## 2. Actors

- **Owner** — sole user. Full control. The only person who may flip paper↔live.
- **The bot** — reads market data, arms/places/exit orders, writes snapshots. Never talks to the UI.
- **The dashboard** — reads snapshots and the local database. **Never calls Fyers.** (Confirmed
  defect to avoid: the account already returns HTTP 429; 107,829 `/positions` calls in the log.)

## 3. Requirements

**R1 — Paper/live switch.**
Three modes: `paper`, `shadow` (reads live books, sends nothing), `live`.
The mode is visible at all times on the page. Flipping is owner-only, confirmed, and recorded with
timestamp in the local DB. `live` additionally requires a dated confirmation (today's date), not a
permanent flag. Open positions and resting stops keep their mode; a flip never re-homes an existing
position. Paper and live data live in separate stores.
*Acceptance:* with a paper confirmation, no code path can send a live order; a mode flip is auditable.

**R2 — Protected / unprotected verdict, per position.**
Every open position shows its stop, read from **both** the orderbook and the GTT book, and a plain
verdict: PROTECTED · UNPROTECTED · OVER-COVERED · UNKNOWN.
*Acceptance:* stopping the Fyers feed shows UNKNOWN, never "unprotected" or "no stop".

**R3 — Ownership.** The bot may modify or cancel only orders it placed itself, recorded at placement
time. An owner-placed order (including any GTT) is displayed, counted as coverage, and never touched.
*Acceptance:* no bot code path can cancel an owner order.

**R4 — "Ready for cup" panel.** The scanner's candidates with rim, trigger, qty, distance to the arm
zone, and last scan time. Scanner health shown, including a stale/failed scan.
*Acceptance:* a failed scan reads FAILED with its error, never as an empty list.

**R5 — Manual cup entry.** The owner adds a cup he spotted (symbol, rim, trigger, qty). It appears in
the bot's watchlist within one cycle, without a restart.
*Acceptance:* added cup is armed by the bot on the next cycle and is visibly sourced as manual.

**R6 — Order management.** View all orders and GTTs with state. Cancel/modify only bot-owned orders
from the page, each action confirmed and logged. Owner orders are shown read-only with a pointer to
the Fyers app.
*Acceptance:* the action log records who did what, when, and the broker's response.

**R7 — Risk and capital, with the arithmetic shown.** Deployed cup notional vs the ₹50,000 budget,
headroom, per-trade defined loss (the ₹750 cap), aggregate open risk, available balance, and the
formula used for each number. When capital is short, say by how much and why.
*Acceptance:* every displayed number is reproducible by hand from the inputs shown beside it.

**R8 — Fyers login.** A **"Connect Fyers"** button using the OAuth redirect flow (the broker redirects
back to a registered callback, exchanged server-side) **and the existing paste-the-link box kept as a
fallback**, because the owner asked for it explicitly. The token is stored 0600, never displayed,
never returned by any endpoint. The page shows only "token valid today: yes/no".
*Acceptance:* no response body or log contains the token or the auth code; logging in never starts a
process.

**R9 — Scanner status.** Last run time, verdict, candidate count, error rate.

**R10 — Account statistics.** Funds, holdings, positions, today's fills, rejections, and entry slippage
against the bot's trigger. Anything Fyers does not expose is labelled as unavailable, not faked.

**R11 — Alerts.** A chronological log of everything the bot alerted, so the owner can see what was
raised and whether it was resolved.

**R12 — Authorisation.** The page sits behind the existing ForwardAuth gate; no endpoint is reachable
unauthenticated; no secrets in the browser.

## 4. Non-goals (explicitly out)

- Replacing the Fyers app for discretionary trading.
- Options analytics (OI, PCR, max pain, Greeks) — **deferred**, pending an owner decision. Not
  scraped from third-party sites.
- Copying OpenAlgo source (AGPL-3.0). Ideas only, clean-room.
- Autonomous live trading without the dated confirmation.

## 5. Where the ideas come from

OpenAlgo (MIT/AGPL — ideas only, no code): durable order intent before the broker call; broker
position as the record reconciled on a cadence; "an exit request is not a flat position until fills
confirm"; repeated actions as successful no-ops; sandbox-only-by-default; Action Center approval
queue. Provenance: `docs/reviews/consultation-brief-37/38`, OpenAlgo docs (2026-11-06).

## 6. Open decisions (owner)

1. Options analytics panel — now or after the cup desk works?
2. Does "Connect Fyers" need to also work from the phone, or desktop-only?
3. Shadow mode: keep as a permanent third mode, or drop it once live is proven?