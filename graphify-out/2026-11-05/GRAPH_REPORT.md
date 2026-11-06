# Graph Report - fyers-cup-bot-forked  (2026-10-29)

## Corpus Check
- 88 files · ~78,705 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 31 file(s) not represented in the graph (top: (none) 6, .example 2, .bak-20261028 2)

## Summary
- 1330 nodes · 2924 edges · 66 communities (50 shown, 16 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 199 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `11a8a251`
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
- test_watchlist_sync.py
- Handler
- test_round2_live_risk.py
- FyersError
- LiveBrokerDouble
- ledger.py
- momentum_screener.py
- FyersClient
- get_lot_size
- 2. Applied File List & Adaptations from Opus's Draft
- new_high_detector.py
- ScanStats
- Cup Strategy — Malkansview ATH Breakout System
- GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools
- main
- WALKTHROUGH — how this bot works, in plain English
- align_tick
- run.py
- test_live_fixes.py
- TPM Rules — TRADING (project-scoped)
- Running locally without Docker (Windows)
- bot.py
- test_log_buffering.py
- test_gap_handling.py
- watchlist_sync.py
- Ledger
- test_round3_live_risk.py
- test_momentum_runner.py
- _mock_client
- FakeFyersClient
- sys
- test_dashboard_exposes_missed_entries_in_payload_and_html
- 3. What was actually broken, and what fixed it
- FakeFyers
- SPEC — Round 3: Close remaining live-risk findings
- pytest
- cup-bot — lean Fyers ATH cup-breakout bot
- dashboard.py
- test_live_entry_guard.py
- FakeFyers
- test_live_failure.py
- test_live_reconciliation.py
- load_watchlist
- _SimpleMonkeypatch
- test_momentum_screener.py
- ._exit_pass
- LiveOrderError
- test_screener_liquidity_filter

## God Nodes (most connected - your core abstractions)
1. `CupBot` - 64 edges
2. `align_tick()` - 44 edges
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
- `1. Where this came from: two independent fix efforts, merged` --references--> `_mutator_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `1. Graphify Evidence & Code Citations` --references--> `CupBot`  [INFERRED]
  docs/handoff/task-182.md → bot.py
- `1. Graphify Provenance` --references--> `CupBot`  [INFERRED]
  docs/handoff/task-183.md → bot.py

## Import Cycles
- None detected.

## Communities (66 total, 16 thin omitted)

### Community 0 - "CupBot"
Cohesion: 0.19
Nodes (4): CupBot, log(), _today(), 2. Where everything is (file map)

### Community 1 - "test_intraday_signal.py"
Cohesion: 0.06
Nodes (29): compute_net_pnl(), detect_signal(), _exit(), initial_stop(), sample_prior_resistance(), simulate_exits(), PaperTracker, PaperTrade (+21 more)

### Community 2 - "PaperBroker"
Cohesion: 0.16
Nodes (3): _now(), PaperBroker, _today()

### Community 3 - "sonacoms_order.py"
Cohesion: 0.08
Nodes (22): 4. Unverified Fyers Field Names Disclosure, _ok(), plain(), stop_limit_buy_payload(), available_funds(), bot_scope(), build_and_check(), Checks (+14 more)

### Community 4 - "os"
Cohesion: 0.11
Nodes (27): alert_breakeven(), alert_buy(), alert_error(), alert_partial_book(), alert_queue(), alert_sl_hit(), alert_trail_exit(), alert_trail_update() (+19 more)

### Community 5 - "App.jsx"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react, react, react-dom, devDependencies, vite, @vitejs/plugin-react, name (+28 more)

### Community 6 - "LiveBroker"
Cohesion: 0.12
Nodes (6): LiveBroker, 5. Confirmation: Existing Thresholds & Live Runner Order Path Untouched, 2. `modify_stop_qty`: atomic-with-fallback, 5. What is verified vs. NOT verified against real Fyers, 3.4 No rate-limit awareness on the orderbook, 3.5 Resizing a resting stop had no safe design

### Community 7 - "backend/main.py"
Cohesion: 0.10
Nodes (22): _post(), add_position_manually(), add_stock(), AddStockBody, close_position_manually(), ConfigUpdate, get_config(), get_conn() (+14 more)

### Community 8 - "nse_screener.py"
Cohesion: 0.06
Nodes (33): 1. Graphify Evidence & Code Citations, Summary of Changes, apply_auth_code(), fresh(), load_env(), login_url(), main(), refresh_token() (+25 more)

### Community 9 - "run_paper.py"
Cohesion: 0.06
Nodes (35): BarBuilder, current_bar(), finalize_bar(), new_bar(), update_bar(), atm_strike(), candidate_symbols(), _is_weekly() (+27 more)

### Community 10 - "auth_ui.py"
Cohesion: 0.16
Nodes (8): apply_from_text(), bot_pids(), clear_stale_lock(), extract_code(), restart_bot(), status(), _today(), 5. What to verify before trusting this with real money

### Community 11 - "test_exchange_constraints.py"
Cohesion: 0.05
Nodes (45): check_duplicate_guard(), check_market_hours(), check_order_tag(), check_order_value_cap(), check_outgoing_price_paths(), check_price_band(), check_product_type(), check_sl_trigger_direction() (+37 more)

### Community 12 - "test_watchlist_sync.py"
Cohesion: 0.16
Nodes (8): _cand_row(), test_budget_refusal_and_arithmetic_reported(), test_dedupe_already_present_symbol_not_added_twice(), test_dry_run_writes_nothing(), test_max_watchlist_cap_enforced(), test_no_trailing_newline_handled_correctly(), test_self_validate_restores_backup_on_load_error(), main()

### Community 13 - "Handler"
Cohesion: 0.26
Nodes (3): Handler, load_watchlist(), pnl_stats()

### Community 14 - "test_round2_live_risk.py"
Cohesion: 0.21
Nodes (16): _bot(), _state(), test_buy_stop_failure_does_not_block_or_alert_armed(), test_exit_pnl_uses_qty_remaining_after_partial(), test_foreign_position_gets_no_sell_stop(), test_gone_position_requires_confirmation_then_cancels_stop(), test_in_flight_rearms_after_order_cancelled(), test_live_place_sell_stop_none_is_failure() (+8 more)

### Community 15 - "FyersError"
Cohesion: 0.09
Nodes (12): 1. Where this came from: two independent fix efforts, merged, FyersError, is_t2t_symbol(), _now_ist(), nse(), _order_id(), _resolve_now(), validate_order() (+4 more)

### Community 18 - "momentum_screener.py"
Cohesion: 0.09
Nodes (15): all_time_prior_high(), atr(), BadCandles, Bar, build_row(), build_row_with_reason(), detect(), fetch_daily() (+7 more)

### Community 19 - "FyersClient"
Cohesion: 0.10
Nodes (4): main(), FyersClient, main(), show()

### Community 20 - "get_lot_size"
Cohesion: 0.16
Nodes (11): check_freeze_quantity(), check_lot_size(), _extract_fo_underlying(), get_freeze_quantity(), get_lot_size(), is_fo_symbol(), split_freeze_quantity(), test_rule2_lot_size_fail() (+3 more)

### Community 21 - "2. Applied File List & Adaptations from Opus's Draft"
Cohesion: 0.12
Nodes (16): _demo(), PosState, sessions_since(), step(), 1. Graphify Provenance, 2. Applied File List & Adaptations from Opus's Draft, 6. Executed Verification Output, Full Repository Pytest Suite & `test_live_fixes.py` (+8 more)

### Community 22 - "new_high_detector.py"
Cohesion: 0.05
Nodes (30): 2. Fix 1 — Nightly Cup Screener Loud Failure & Status Artifact (`nse_screener.py`), 3. Fix 2 — Separate Alert-Only New-High + Volume Detector (`new_high_detector.py`), 4. Note on Cron / Prompt Line Update (Not Edited in Production), A. Clean Zero-Candidate Run (2,364 symbols, 0 errors -> `verdict=OK`, `EXIT_CODE=0`), A. Positive Fixtures (`POS_ATH`, `POS_52W`) & Per-Clause Negative Controls (`NEG_LOW_VOL`, `NEG_BOT_THIRD`, `NEG_LOW_AVG_VOL`, `NEG_NOT_HIGH`), B. Degraded Run (2,364 symbols, 80 errors = 3.38% -> `verdict=DEGRADED`, `EXIT_CODE=0`), B. Proof It Places No Orders (AST Import Audit of `new_high_detector.py`), C. All-Fail Run (2,364 symbols, 2,364 errors = 100.00% -> `verdict=FAILED`, `EXIT_CODE=1`) (+22 more)

### Community 23 - "ScanStats"
Cohesion: 0.11
Nodes (11): 3. Owner-Confirmed Parameters & Pinning Tests, compute_cup_levels(), judge(), ScanStats, size_qty_in_band(), compute_plan(), test_default_floor_requires_2000_symbols_ok(), test_loss_band_boundary_controls_qty_15_16_17_and_budget_rejection() (+3 more)

### Community 24 - "Cup Strategy — Malkansview ATH Breakout System"
Cohesion: 0.20
Nodes (9): 1. Configure, 2. Start, 3. Access, Bulk Import, Cup Strategy — Malkansview ATH Breakout System, How it works, Phase 2 (Fyers API integration), Setup in 3 steps (+1 more)

### Community 25 - "GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools"
Cohesion: 0.20
Nodes (9): 1. Smart Stop-loss & Target (replaced legacy Bracket BO / Cover CO), 2. Trailing Stop-Loss (Smart Trail order), 3. TP/SL offsets on a normal/SL-M order, 4. GTT multi-leg (OCO) — `place_gtt_order`, GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools, Mapping to our cup rules (SL 6% · breakeven +10% · partial-½ +20% · trail 10% of high), Open question to Fyers, Recommended next step (Route B) (+1 more)

### Community 26 - "main"
Cohesion: 0.15
Nodes (18): 1. Graphify Provenance, 2. Audit of Every Output & CLI Path in `momentum_screener.py`, 3. Minimal Diff (`momentum_screener.py`), 4. New Tests & Full Repository Test Suite Output, 5. Real CLI Verification on a Fresh Nested `--out-dir` (40 Symbols), Full Repository Test Suite, Handoff — Task 185: Create Missing `--out-dir` Parent Directories in `momentum_screener.py`, New Tests Added in `tests/test_momentum_screener.py` (+10 more)

### Community 27 - "WALKTHROUGH — how this bot works, in plain English"
Cohesion: 0.20
Nodes (9): 1. What the bot does, in one paragraph, 2. The jobs, in the order they run each day, 3. The money rules (the guards that keep you safe), 4. The files that matter, 5. `watchlist.csv` — the most important file to understand, 6. Where to look when something is wrong, 7. Run the tests, 8. Honest limitation: this is a ONE-strategy bot (+1 more)

### Community 28 - "align_tick"
Cohesion: 0.22
Nodes (11): align_tick(), _is_tick_multiple(), test_align_tick_exact_multiples_unchanged(), test_align_tick_nazara_and_lalpathlab(), test_align_tick_overridable_via_env_and_module_constant(), test_align_tick_round_up_and_round_down(), test_align_tick_three_decimal_inputs(), test_nazara_never_reaches_broker_unaligned_and_lalpathlab_unchanged() (+3 more)

### Community 29 - "run.py"
Cohesion: 0.07
Nodes (28): get_token_totp(), main(), manual_login(), _save_token(), totp_login(), _totp_now(), TotpLoginError, 6. TOTP auto-login (`auth.py`) (+20 more)

### Community 30 - "test_live_fixes.py"
Cohesion: 0.33
Nodes (12): check(), fixed_price(), open_position(), test_adoption_scope(), test_day_roll(), test_engine_untouched(), test_fallback_exit(), test_live_feed() (+4 more)

### Community 31 - "TPM Rules — TRADING (project-scoped)"
Cohesion: 0.33
Nodes (5): Channel map, Persona, TPM Rules — TRADING (project-scoped), Trading invariants (high-stakes — never violated), Working agreements

### Community 32 - "Running locally without Docker (Windows)"
Cohesion: 0.40
Nodes (4): Notes / differences from the Docker setup, One-time setup (already done), Running locally without Docker (Windows), Start the app (run each in its own terminal)

### Community 33 - "bot.py"
Cohesion: 0.07
Nodes (14): _demo(), ScriptedFeed, test_normal_in_band_entry_arms_and_fills_without_missed_entry(), test_bot_lifecycle_records_to_ledger(), test_capital_budget_allows_within(), test_capital_budget_blocks_arm_when_breached(), test_duplicate_status_is_idempotent(), test_ledger_upsert_and_report() (+6 more)

### Community 34 - "test_log_buffering.py"
Cohesion: 0.12
Nodes (4): test_cycle_summary_print_has_explicit_flush(), test_guard_degrades_safely_without_reconfigure(), test_main_configures_line_buffering_and_logs_immediately(), test_redirected_file_stdout_flushes_immediately_in_process()

### Community 35 - "test_gap_handling.py"
Cohesion: 0.13
Nodes (6): _state(), test_gap_down_open_position_market_sells_full_remaining_qty_without_rearming_stop(), test_gap_down_with_stale_stop_id_clears_and_market_sells_without_rearm(), test_gap_up_dedupes_across_cycles_and_does_not_chase_on_pullback(), test_gap_up_records_missed_entry_and_alerts_once(), test_notify_missed_entry_message_states_symbol_trigger_and_price()

### Community 36 - "watchlist_sync.py"
Cohesion: 0.15
Nodes (11): test_rule6_watchlist_sync_excludes_t2t_candidates(), test_watchlist_sync_aligns_trigger_and_rim(), _build_watchlist_csv(), _load_env_file(), _print_summary(), _read_existing_watchlist(), _read_screener_candidates(), resolve_capital_budget() (+3 more)

### Community 44 - "test_round3_live_risk.py"
Cohesion: 0.31
Nodes (9): _bot(), _state(), test_cancel_failure_during_gone_keeps_orphan_and_alerts(), test_cancel_failure_orphan_retried_next_cycle(), test_entry_failure_does_not_starve_exit_or_heal(), test_market_sell_none_result_in_fallback_exit_alerts(), test_modify_stop_none_result_alerts_and_marks_stop_missing(), test_reconcile_qty_cancel_failure_does_not_stack_and_alerts() (+1 more)

### Community 45 - "test_momentum_runner.py"
Cohesion: 0.29
Nodes (10): _bot(), _entry_day_n_sessions_ago(), test_cup_row_keeps_engine_default_stop(), test_expired_momentum_row_never_arms(), test_momentum_fill_uses_row_stop(), test_momentum_row_arms_buy_stop_near_rim(), test_momentum_stop_above_fill_falls_back_to_engine_default(), test_time_stop_cancels_stop_then_sells() (+2 more)

### Community 46 - "_mock_client"
Cohesion: 0.17
Nodes (6): _mock_client(), test_preflight_advisory_violation_warns_and_still_sends(), test_preflight_happy_path_valid_orders_pass_untouched(), test_preflight_hard_block_rules_each_raise_with_rule_named(), test_preflight_multiple_violations_reports_all_of_them(), test_preflight_wiring_every_order_method_calls_validate_order_before_http()

### Community 47 - "FakeFyersClient"
Cohesion: 0.19
Nodes (3): FakeFyersClient, test_live_broker_aligns_all_stop_methods(), test_live_broker_modify_stop_qty_fallback_aligns_stop()

### Community 50 - "3. What was actually broken, and what fixed it"
Cohesion: 0.17
Nodes (11): 1. One-paragraph summary, 3.10 `test_live_order.py` itself had a bug, 3.2 `modify_order` sent a payload Fyers would reject, 3.3 Naive local time broke day-roll logic, 3.6 A cancelled stop with unchanged quantity was invisible, 3.8 Manual daily browser login, 3.9 `run.py` had no position cap, no funds check, no T2T guard, 3. What was actually broken, and what fixed it (+3 more)

### Community 52 - "SPEC — Round 3: Close remaining live-risk findings"
Cohesion: 0.25
Nodes (7): Constraints (unchanged), Deliverables in final reply, R3-1 (CRITICAL, NEW-1): `_reconcile_qty` MUST cancel/modify the old stop before re-placing — never stack sell-stops., R3-2 (CRITICAL, NEW-3): an entry-side failure must NOT starve exit management / the heal., R3-3 (from finding #4): `_cancel_tolerant` must NOT silently swallow a failed cancel during gone-cleanup., R3-4 (from finding #7): treat `None` as FAILURE for LIVE mutators (cancel/market_sell/modify_stop)., SPEC — Round 3: Close remaining live-risk findings

### Community 54 - "cup-bot — lean Fyers ATH cup-breakout bot"
Cohesion: 0.22
Nodes (8): cup-bot — lean Fyers ATH cup-breakout bot, Daily run, Docker, Files, Modes (in `.env`), Security, Setup, Strategy

### Community 56 - "test_live_entry_guard.py"
Cohesion: 0.43
Nodes (6): _bot(), _state(), test_entry_pass_rearms_after_in_flight_order_cancelled(), test_entry_pass_skips_existing_position(), test_entry_pass_skips_open_order(), test_entry_pass_skips_symbol_in_pos_state()

### Community 57 - "FakeFyers"
Cohesion: 0.29
Nodes (3): Throttle, FakeFyers, test_counter_wrapper_counts_every_exception_by_type()

### Community 58 - "test_live_failure.py"
Cohesion: 0.57
Nodes (5): _bot(), _state(), test_exit_pass_market_sell_failure_keeps_resized_stop_and_alerts(), test_exit_pass_modify_stop_failure_alerts_and_self_heals(), test_partial_stop_resize_failure_does_not_double_place()

### Community 59 - "test_live_reconciliation.py"
Cohesion: 0.52
Nodes (5): _bot(), _state(), test_live_reconcile_does_not_duplicate_sell_stop(), test_live_reconcile_gone_position_cleans_up_no_phantom_sell_stop(), test_live_reconcile_new_position_creates_pos_state_and_sell_stop()

### Community 60 - "load_watchlist"
Cohesion: 0.22
Nodes (8): AGENTS.md — read this first: start with the graph, not grep, Human-readable orientation, Safety rules for this repo — LIVE MONEY, Your first move in this repo, load_watchlist(), test_load_watchlist_cup_rows_unchanged(), test_load_watchlist_momentum_rows(), test_load_watchlist_rejects_stop_not_below_trigger()

### Community 62 - "test_momentum_screener.py"
Cohesion: 0.17
Nodes (17): make_series(), _run_main(), screen(), test_52w_high_that_is_not_an_ath_is_labelled_52w(), test_clean_zero_candidate_run_is_distinguishable_from_all_fail_run(), test_close_exactly_at_two_thirds_passes(), test_live_fyers_history_skipped_when_token_stale(), test_negative_close_below_prior_52w_high() (+9 more)

### Community 63 - "._exit_pass"
Cohesion: 0.14
Nodes (14): _cancel_ok(), _mutator_ok(), 3. Two reconciliation nets, and why both matter, 4. Catch-and-alert instead of raise-and-abort, 7. New `.env` knobs from this branch, 8. Test suite map, Live-mode design notes (for whoever/whatever picks this up next — "Hermes"), 3.7 A modify/sell/cancel failure used to fail *silently* (+6 more)

### Community 65 - "test_screener_liquidity_filter"
Cohesion: 0.50
Nodes (3): test_screener_liquidity_filter(), history(), _make_df()

## Knowledge Gaps
- **78 isolated node(s):** `name`, `version`, `type`, `dev`, `build` (+73 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 505 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CupBot` connect `CupBot` to `LiveOrderError`, `bot.py`, `test_gap_handling.py`, `nse_screener.py`, `test_round3_live_risk.py`, `test_momentum_runner.py`, `test_round2_live_risk.py`, `2. Applied File List & Adaptations from Opus's Draft`, `test_live_entry_guard.py`, `test_live_failure.py`, `test_live_reconciliation.py`, `align_tick`, `run.py`, `test_live_fixes.py`, `._exit_pass`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Why does `Ledger` connect `Ledger` to `bot.py`, `test_gap_handling.py`, `ledger.py`, `test_dashboard_exposes_missed_entries_in_payload_and_html`, `dashboard.py`, `run.py`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Why does `FyersClient` connect `FyersClient` to `sonacoms_order.py`, `nse_screener.py`, `run_paper.py`, `test_exchange_constraints.py`, `_mock_client`, `FyersError`, `sys`, `momentum_screener.py`, `2. Applied File List & Adaptations from Opus's Draft`, `new_high_detector.py`, `main`, `run.py`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `CupBot` (e.g. with `Tracker` and `1. Graphify Evidence & Code Citations`) actually correct?**
  _`CupBot` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `FyersError` (e.g. with `1. Graphify Evidence & Code Citations` and `Summary of Design & Explicit Fyers Market-Data Capability Note`) actually correct?**
  _`FyersError` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Are the 14 inferred relationships involving `FyersClient` (e.g. with `main()` and `1. Graphify Evidence & Code Citations`) actually correct?**
  _`FyersClient` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `Ledger` (e.g. with `App` and `Tracker`) actually correct?**
  _`Ledger` has 2 INFERRED edges - model-reasoned connections that need verification._