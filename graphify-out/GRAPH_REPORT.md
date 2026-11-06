# Graph Report - fyers-cup-bot-forked  (2026-11-06)

## Corpus Check
- 89 files · ~80,298 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 37 file(s) not represented in the graph (top: (none) 6, .example 2, .bak-20261028 2)

## Summary
- 1345 nodes · 2951 edges · 70 communities (55 shown, 15 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 199 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e4b506aa`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- CupBot
- test_intraday_signal.py
- PaperBroker
- sonacoms_order.py
- os
- App.jsx
- LiveBroker
- backend/main.py
- nse_screener.py
- run_paper.py
- auth_ui.py
- test_exchange_constraints.py
- watchlist_sync.py
- dashboard.py
- test_round2_live_risk.py
- fyers_client.py
- symbols.py
- 2. Applied File List & Adaptations from Opus's Draft
- momentum_screener.py
- FyersClient
- get_lot_size
- test_momentum_runner.py
- new_high_detector.py
- ScanStats
- Cup Strategy — Malkansview ATH Breakout System
- GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools
- main
- WALKTHROUGH — how this bot works, in plain English
- align_tick
- auth.py
- test_live_fixes.py
- TPM Rules — TRADING (project-scoped)
- Running locally without Docker (Windows)
- Tracker
- run.py
- test_gap_handling.py
- FyersError
- Ledger
- test_round3_live_risk.py
- validate_order
- _mock_client
- FakeFyersClient
- notify.py
- exchange_constraints.py
- 3. What was actually broken, and what fixed it
- FakeFyers
- ._reconcile_live
- Handoff — Task 182: Nightly Screener Loud-Failure Verdict & Separate Alert-Only New-High Detector
- cup-bot — lean Fyers ATH cup-breakout bot
- ScriptedFeed
- .feed
- FakeFyers
- Checks
- test_live_reconciliation.py
- bot.py
- check_price_band
- test_momentum_screener.py
- ._exit_pass
- LiveOrderError
- check_product_type
- check_validity
- _FixtureFyersClient
- BadCandles

## God Nodes (most connected - your core abstractions)
1. `CupBot` - 69 edges
2. `align_tick()` - 45 edges
3. `FyersError` - 44 edges
4. `FyersClient` - 44 edges
5. `Ledger` - 41 edges
6. `PaperBroker` - 39 edges
7. `LiveBroker` - 39 edges
8. `nse()` - 29 edges
9. `Tracker` - 26 edges
10. `validate_order()` - 24 edges

## Surprising Connections (you probably didn't know these)
- `5. What is verified vs. NOT verified against real Fyers` --references--> `status()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → auth_ui.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `_cancel_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `4. Catch-and-alert instead of raise-and-abort` --references--> `_cancel_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `_mutator_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `4. Catch-and-alert instead of raise-and-abort` --references--> `_mutator_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py

## Import Cycles
- None detected.

## Communities (70 total, 15 thin omitted)

### Community 1 - "test_intraday_signal.py"
Cohesion: 0.06
Nodes (29): compute_net_pnl(), detect_signal(), _exit(), initial_stop(), sample_prior_resistance(), simulate_exits(), PaperTracker, PaperTrade (+21 more)

### Community 2 - "PaperBroker"
Cohesion: 0.13
Nodes (4): _now(), PaperBroker, _today(), test_paper_broker_aligns_all_stop_methods()

### Community 3 - "sonacoms_order.py"
Cohesion: 0.14
Nodes (16): 4. Unverified Fyers Field Names Disclosure, is_t2t_symbol(), plain(), stop_limit_buy_payload(), build_and_check(), deployed_notional(), held_qty(), load_asm() (+8 more)

### Community 4 - "os"
Cohesion: 0.10
Nodes (27): alert_breakeven(), alert_buy(), alert_error(), alert_partial_book(), alert_queue(), alert_sl_hit(), alert_trail_exit(), alert_trail_update() (+19 more)

### Community 5 - "App.jsx"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react, react, react-dom, devDependencies, vite, @vitejs/plugin-react, name (+28 more)

### Community 7 - "backend/main.py"
Cohesion: 0.11
Nodes (22): _post(), add_position_manually(), add_stock(), AddStockBody, close_position_manually(), ConfigUpdate, get_config(), get_conn() (+14 more)

### Community 8 - "nse_screener.py"
Cohesion: 0.06
Nodes (32): Summary of Changes, apply_auth_code(), fresh(), load_env(), login_url(), main(), refresh_token(), _save_token() (+24 more)

### Community 9 - "run_paper.py"
Cohesion: 0.08
Nodes (17): BarBuilder, current_bar(), finalize_bar(), new_bar(), update_bar(), build_track_symbols(), is_market_hours(), main() (+9 more)

### Community 10 - "auth_ui.py"
Cohesion: 0.10
Nodes (17): apply_from_text(), bot_pids(), clear_stale_lock(), extract_code(), restart_bot(), status(), _today(), 1. One-paragraph summary (+9 more)

### Community 11 - "test_exchange_constraints.py"
Cohesion: 0.13
Nodes (14): check_order_tag(), check_order_value_cap(), check_symbol_format(), check_t2t_series(), check_tick_size(), test_rule11_order_tag_pass_and_fail(), test_rule13_symbol_format_pass_and_fail(), test_rule1_fyers_client_modify_order_aligns_limit_and_stop() (+6 more)

### Community 12 - "watchlist_sync.py"
Cohesion: 0.06
Nodes (24): test_rule6_watchlist_sync_excludes_t2t_candidates(), test_watchlist_sync_aligns_trigger_and_rim(), _cand_row(), _SimpleCapsys, _SimpleMonkeypatch, test_budget_refusal_and_arithmetic_reported(), test_dedupe_already_present_symbol_not_added_twice(), test_dry_run_writes_nothing() (+16 more)

### Community 13 - "dashboard.py"
Cohesion: 0.10
Nodes (6): App, Handler, load_watchlist(), main(), pnl_stats(), test_dashboard_exposes_missed_entries_in_payload_and_html()

### Community 14 - "test_round2_live_risk.py"
Cohesion: 0.06
Nodes (25): alert_log(), double(), LiveBrokerDouble, _bot(), _state(), test_entry_pass_rearms_after_in_flight_order_cancelled(), test_entry_pass_skips_existing_position(), test_entry_pass_skips_open_order() (+17 more)

### Community 15 - "fyers_client.py"
Cohesion: 0.12
Nodes (5): _now_ist(), _resolve_now(), validate_order(), classify_violations(), get_violation_rule()

### Community 16 - "symbols.py"
Cohesion: 0.12
Nodes (18): atm_strike(), candidate_symbols(), _is_weekly(), month_code_3(), month_letter(), monthly_symbol(), next_week_days(), resolve_atm_symbols() (+10 more)

### Community 17 - "2. Applied File List & Adaptations from Opus's Draft"
Cohesion: 0.12
Nodes (14): 1. Graphify Provenance, 2. Applied File List & Adaptations from Opus's Draft, 6. Executed Verification Output, Full Repository Pytest Suite & `test_live_fixes.py`, Handoff — Task 183: Momentum Screener & SONACOMS Order Module (Owner-Confirmed Cup Parameters), New Test Suite (`tests/test_momentum_screener.py` & `tests/test_momentum_runner.py`), Offline Screener Run Against Fixtures, atr() (+6 more)

### Community 18 - "momentum_screener.py"
Cohesion: 0.12
Nodes (10): all_time_prior_high(), Bar, build_row(), build_row_with_reason(), compute_cup_levels(), detect(), fetch_daily(), next_weekday() (+2 more)

### Community 19 - "FyersClient"
Cohesion: 0.08
Nodes (9): main(), 1. Graphify Evidence & Code Citations, Summary of Design & Explicit Fyers Market-Data Capability Note, FyersClient, nse(), main(), show(), main() (+1 more)

### Community 20 - "get_lot_size"
Cohesion: 0.16
Nodes (11): check_freeze_quantity(), check_lot_size(), _extract_fo_underlying(), get_freeze_quantity(), get_lot_size(), is_fo_symbol(), split_freeze_quantity(), test_rule2_lot_size_fail() (+3 more)

### Community 21 - "test_momentum_runner.py"
Cohesion: 0.09
Nodes (25): AGENTS.md — read this first: start with the graph, not grep, Human-readable orientation, Safety rules for this repo — LIVE MONEY, Your first move in this repo, _demo(), PosState, sessions_since(), step() (+17 more)

### Community 22 - "new_high_detector.py"
Cohesion: 0.05
Nodes (21): classify_error(), compute_verdict(), evaluate_bars(), fetch_nse_symbols(), main(), _normalize_history_response(), now_ist(), ReadOnlyFyersDataAdapter (+13 more)

### Community 23 - "ScanStats"
Cohesion: 0.16
Nodes (7): 3. Owner-Confirmed Parameters & Pinning Tests, judge(), ScanStats, test_default_floor_requires_2000_symbols_ok(), test_sonacoms_acceptance_fixture(), test_stale_majority_fails_the_run(), test_verdict_error_rate_bands()

### Community 24 - "Cup Strategy — Malkansview ATH Breakout System"
Cohesion: 0.20
Nodes (9): 1. Configure, 2. Start, 3. Access, Bulk Import, Cup Strategy — Malkansview ATH Breakout System, How it works, Phase 2 (Fyers API integration), Setup in 3 steps (+1 more)

### Community 25 - "GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools"
Cohesion: 0.20
Nodes (9): 1. Smart Stop-loss & Target (replaced legacy Bracket BO / Cover CO), 2. Trailing Stop-Loss (Smart Trail order), 3. TP/SL offsets on a normal/SL-M order, 4. GTT multi-leg (OCO) — `place_gtt_order`, GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools, Mapping to our cup rules (SL 6% · breakeven +10% · partial-½ +20% · trail 10% of high), Open question to Fyers, Recommended next step (Route B) (+1 more)

### Community 26 - "main"
Cohesion: 0.13
Nodes (20): 1. Graphify Provenance, 2. Audit of Every Output & CLI Path in `momentum_screener.py`, 3. Minimal Diff (`momentum_screener.py`), 4. New Tests & Full Repository Test Suite Output, 5. Real CLI Verification on a Fresh Nested `--out-dir` (40 Symbols), Full Repository Test Suite, Handoff — Task 185: Create Missing `--out-dir` Parent Directories in `momentum_screener.py`, New Tests Added in `tests/test_momentum_screener.py` (+12 more)

### Community 27 - "WALKTHROUGH — how this bot works, in plain English"
Cohesion: 0.20
Nodes (9): 1. What the bot does, in one paragraph, 2. The jobs, in the order they run each day, 3. The money rules (the guards that keep you safe), 4. The files that matter, 5. `watchlist.csv` — the most important file to understand, 6. Where to look when something is wrong, 7. Run the tests, 8. Honest limitation: this is a ONE-strategy bot (+1 more)

### Community 28 - "align_tick"
Cohesion: 0.24
Nodes (10): align_tick(), _is_tick_multiple(), test_align_tick_exact_multiples_unchanged(), test_align_tick_nazara_and_lalpathlab(), test_align_tick_overridable_via_env_and_module_constant(), test_align_tick_round_up_and_round_down(), test_align_tick_three_decimal_inputs(), test_nazara_never_reaches_broker_unaligned_and_lalpathlab_unchanged() (+2 more)

### Community 29 - "auth.py"
Cohesion: 0.12
Nodes (12): get_token_totp(), main(), manual_login(), _save_token(), totp_login(), _totp_now(), TotpLoginError, 6. TOTP auto-login (`auth.py`) (+4 more)

### Community 30 - "test_live_fixes.py"
Cohesion: 0.33
Nodes (12): check(), fixed_price(), open_position(), test_adoption_scope(), test_day_roll(), test_engine_untouched(), test_fallback_exit(), test_live_feed() (+4 more)

### Community 31 - "TPM Rules — TRADING (project-scoped)"
Cohesion: 0.33
Nodes (5): Channel map, Persona, TPM Rules — TRADING (project-scoped), Trading invariants (high-stakes — never violated), Working agreements

### Community 32 - "Running locally without Docker (Windows)"
Cohesion: 0.40
Nodes (4): Notes / differences from the Docker setup, One-time setup (already done), Running locally without Docker (Windows), Start the app (run each in its own terminal)

### Community 33 - "Tracker"
Cohesion: 0.08
Nodes (9): test_gap_up_dedupes_across_cycles_and_does_not_chase_on_pullback(), test_gap_up_records_missed_entry_and_alerts_once(), test_duplicate_status_is_idempotent(), test_ledger_upsert_and_report(), test_report_flags_awaiting_ready_and_cap_full(), test_report_pre_trade_split_by_price(), test_tracker_error_neither_crashes_nor_touches_good_state(), test_tracker_maps_alerts_to_ledger() (+1 more)

### Community 34 - "run.py"
Cohesion: 0.18
Nodes (8): _acquire_single_instance(), _configure_stdout(), env(), _funds_preflight(), is_market_hours(), main(), bot_scope(), test_redirected_file_stdout_flushes_immediately_in_process()

### Community 35 - "test_gap_handling.py"
Cohesion: 0.18
Nodes (5): _state(), test_gap_down_open_position_market_sells_full_remaining_qty_without_rearming_stop(), test_gap_down_with_stale_stop_id_clears_and_market_sells_without_rearm(), test_normal_in_band_entry_arms_and_fills_without_missed_entry(), test_notify_missed_entry_message_states_symbol_trigger_and_price()

### Community 36 - "FyersError"
Cohesion: 0.15
Nodes (9): 1. Where this came from: two independent fix efforts, merged, FyersError, _ok(), _order_id(), 3.1 Fyers responses were never validated, available_funds(), circuit_band(), test_rule6_fyers_client_hard_refuses_t2t_stops() (+1 more)

### Community 43 - "Ledger"
Cohesion: 0.16
Nodes (3): Ledger, _now(), _today()

### Community 44 - "test_round3_live_risk.py"
Cohesion: 0.18
Nodes (14): _cancel_ok(), _mutator_ok(), 3.7 A modify/sell/cancel failure used to fail *silently*, R3-3 (from finding #4): `_cancel_tolerant` must NOT silently swallow a failed cancel during gone-cleanup., _bot(), _state(), test_cancel_failure_during_gone_keeps_orphan_and_alerts(), test_cancel_failure_orphan_retried_next_cycle() (+6 more)

### Community 45 - "validate_order"
Cohesion: 0.13
Nodes (11): check_duplicate_guard(), check_sl_trigger_direction(), _normalize_side(), validate_order(), test_rule10_duplicate_guard_fail(), test_rule10_duplicate_guard_pass(), test_rule12_sl_trigger_direction_pass_and_fail(), test_strict_unverifiable_surfaces_missing_live_feeds() (+3 more)

### Community 46 - "_mock_client"
Cohesion: 0.17
Nodes (6): _mock_client(), test_preflight_advisory_violation_warns_and_still_sends(), test_preflight_happy_path_valid_orders_pass_untouched(), test_preflight_hard_block_rules_each_raise_with_rule_named(), test_preflight_multiple_violations_reports_all_of_them(), test_preflight_wiring_every_order_method_calls_validate_order_before_http()

### Community 47 - "FakeFyersClient"
Cohesion: 0.19
Nodes (3): FakeFyersClient, test_live_broker_aligns_all_stop_methods(), test_live_broker_modify_stop_qty_fallback_aligns_stop()

### Community 48 - "notify.py"
Cohesion: 0.23
Nodes (11): armed(), breakeven(), entry(), error(), exit_(), funds_status(), missed_entry(), partial() (+3 more)

### Community 49 - "exchange_constraints.py"
Cohesion: 0.21
Nodes (7): check_market_hours(), check_outgoing_price_paths(), main(), _to_ist(), test_rule1_every_outgoing_price_path_uses_align_tick(), test_rule9_market_hours_fail(), test_rule9_market_hours_pass()

### Community 50 - "3. What was actually broken, and what fixed it"
Cohesion: 0.18
Nodes (9): 2. `modify_stop_qty`: atomic-with-fallback, 3.10 `test_live_order.py` itself had a bug, 3.2 `modify_order` sent a payload Fyers would reject, 3.3 Naive local time broke day-roll logic, 3.5 Resizing a resting stop had no safe design, 3.6 A cancelled stop with unchanged quantity was invisible, 3.8 Manual daily browser login, 3.9 `run.py` had no position cap, no funds check, no T2T guard (+1 more)

### Community 52 - "._reconcile_live"
Cohesion: 0.16
Nodes (7): 2. Where everything is (file map), Constraints (unchanged), Deliverables in final reply, R3-1 (CRITICAL, NEW-1): `_reconcile_qty` MUST cancel/modify the old stop before re-placing — never stack sell-stops., R3-2 (CRITICAL, NEW-3): an entry-side failure must NOT starve exit management / the heal., R3-4 (from finding #7): treat `None` as FAILURE for LIVE mutators (cancel/market_sell/modify_stop)., SPEC — Round 3: Close remaining live-risk findings

### Community 53 - "Handoff — Task 182: Nightly Screener Loud-Failure Verdict & Separate Alert-Only New-High Detector"
Cohesion: 0.17
Nodes (11): 2. Fix 1 — Nightly Cup Screener Loud Failure & Status Artifact (`nse_screener.py`), 3. Fix 2 — Separate Alert-Only New-High + Volume Detector (`new_high_detector.py`), 4. Note on Cron / Prompt Line Update (Not Edited in Production), A. Clean Zero-Candidate Run (2,364 symbols, 0 errors -> `verdict=OK`, `EXIT_CODE=0`), A. Positive Fixtures (`POS_ATH`, `POS_52W`) & Per-Clause Negative Controls (`NEG_LOW_VOL`, `NEG_BOT_THIRD`, `NEG_LOW_AVG_VOL`, `NEG_NOT_HIGH`), B. Degraded Run (2,364 symbols, 80 errors = 3.38% -> `verdict=DEGRADED`, `EXIT_CODE=0`), B. Proof It Places No Orders (AST Import Audit of `new_high_detector.py`), C. All-Fail Run (2,364 symbols, 2,364 errors = 100.00% -> `verdict=FAILED`, `EXIT_CODE=1`) (+3 more)

### Community 54 - "cup-bot — lean Fyers ATH cup-breakout bot"
Cohesion: 0.22
Nodes (8): cup-bot — lean Fyers ATH cup-breakout bot, Daily run, Docker, Files, Modes (in `.env`), Security, Setup, Strategy

### Community 55 - "ScriptedFeed"
Cohesion: 0.22
Nodes (5): ScriptedFeed, test_bot_lifecycle_records_to_ledger(), test_capital_budget_allows_within(), test_capital_budget_blocks_arm_when_breached(), test_paper_lifecycle_regression()

### Community 57 - "FakeFyers"
Cohesion: 0.22
Nodes (4): Throttle, FakeFyers, test_counter_wrapper_counts_every_exception_by_type(), test_loss_band_boundary_controls_qty_15_16_17_and_budget_rejection()

### Community 59 - "test_live_reconciliation.py"
Cohesion: 0.52
Nodes (5): _bot(), _state(), test_live_reconcile_does_not_duplicate_sell_stop(), test_live_reconcile_gone_position_cleans_up_no_phantom_sell_stop(), test_live_reconcile_new_position_creates_pos_state_and_sell_stop()

### Community 60 - "bot.py"
Cohesion: 0.47
Nodes (3): _demo(), log(), _today()

### Community 61 - "check_price_band"
Cohesion: 0.40
Nodes (4): check_price_band(), compute_price_band(), test_rule4_price_band_fail(), test_rule4_price_band_pass()

### Community 62 - "test_momentum_screener.py"
Cohesion: 0.17
Nodes (17): make_series(), _run_main(), screen(), test_52w_high_that_is_not_an_ath_is_labelled_52w(), test_clean_zero_candidate_run_is_distinguishable_from_all_fail_run(), test_close_exactly_at_two_thirds_passes(), test_live_fyers_history_skipped_when_token_stale(), test_negative_close_below_prior_52w_high() (+9 more)

### Community 63 - "._exit_pass"
Cohesion: 0.18
Nodes (10): 3. Two reconciliation nets, and why both matter, 4. Catch-and-alert instead of raise-and-abort, 7. New `.env` knobs from this branch, 8. Test suite map, Live-mode design notes (for whoever/whatever picks this up next — "Hermes"), Constraints (unchanged), CRITICAL fixes (each = failing test first), Deliverables in final reply (+2 more)

### Community 65 - "check_product_type"
Cohesion: 0.40
Nodes (4): check_product_type(), describe_product_type(), test_rule8_product_type_fail(), test_rule8_product_type_pass()

### Community 66 - "check_validity"
Cohesion: 0.40
Nodes (4): check_validity(), will_stop_survive_overnight(), test_rule7_validity_fail(), test_rule7_validity_pass()

## Knowledge Gaps
- **78 isolated node(s):** `name`, `version`, `type`, `dev`, `build` (+73 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 513 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CupBot` connect `CupBot` to `LiveOrderError`, `Tracker`, `run.py`, `test_gap_handling.py`, `auth_ui.py`, `test_round3_live_risk.py`, `align_tick`, `test_round2_live_risk.py`, `2. Applied File List & Adaptations from Opus's Draft`, `FyersClient`, `._reconcile_live`, `test_momentum_runner.py`, `ScriptedFeed`, `test_live_reconciliation.py`, `bot.py`, `test_live_fixes.py`, `._exit_pass`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._
- **Why does `Ledger` connect `Ledger` to `Tracker`, `run.py`, `test_gap_handling.py`, `dashboard.py`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Why does `align_tick()` connect `align_tick` to `CupBot`, `PaperBroker`, `sonacoms_order.py`, `LiveBroker`, `nse_screener.py`, `test_exchange_constraints.py`, `watchlist_sync.py`, `fyers_client.py`, `exchange_constraints.py`, `3. What was actually broken, and what fixed it`, `FyersClient`, `._reconcile_live`, `momentum_screener.py`, `2. Applied File List & Adaptations from Opus's Draft`, `bot.py`, `check_price_band`, `._exit_pass`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `CupBot` (e.g. with `Tracker` and `1. Graphify Evidence & Code Citations`) actually correct?**
  _`CupBot` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `FyersError` (e.g. with `1. Graphify Evidence & Code Citations` and `Summary of Design & Explicit Fyers Market-Data Capability Note`) actually correct?**
  _`FyersError` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Are the 14 inferred relationships involving `FyersClient` (e.g. with `main()` and `1. Graphify Evidence & Code Citations`) actually correct?**
  _`FyersClient` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `Ledger` (e.g. with `App` and `Tracker`) actually correct?**
  _`Ledger` has 2 INFERRED edges - model-reasoned connections that need verification._