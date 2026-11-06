# Graph Report - fyers-cup-bot-forked  (2026-10-28)

## Corpus Check
- 81 files · ~67,393 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: (none) 6, .example 2, .csv 2)

## Summary
- 1133 nodes · 2388 edges · 64 communities (50 shown, 14 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 134 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3d53aa4e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- CupBot
- test_intraday_signal.py
- ._save
- Tracker
- os
- App.jsx
- LiveBroker
- backend/main.py
- nse_screener.py
- run_paper.py
- auth_ui.py
- validate_order
- watchlist_sync.py
- Handler
- test_round2_live_risk.py
- FyersError
- LiveBrokerDouble
- ._conn
- run.py
- FyersClient
- plain
- test_exchange_constraints.py
- test_new_high_detector.py
- notify.py
- Cup Strategy — Malkansview ATH Breakout System
- GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools
- new_high_detector.py
- WALKTHROUGH — how this bot works, in plain English
- align_tick
- auth.py
- test_live_fixes.py
- TPM Rules — TRADING (project-scoped)
- Running locally without Docker (Windows)
- PaperBroker
- test_log_buffering.py
- test_gap_handling.py
- fyers_daily_auth.py
- Ledger
- test_round3_live_risk.py
- totp_login
- _mock_client
- FakeFyersClient
- nse
- test_dashboard_exposes_missed_entries_in_payload_and_html
- exchange_constraints.py
- is_t2t_symbol
- SPEC — Round 3: Close remaining live-risk findings
- ReadOnlyFyersDataAdapter
- 1. Graphify Evidence & Code Citations
- dashboard.py
- check_price_band
- check_validity
- check_product_type
- ledger.py
- AGENTS.md — read this first: start with the graph, not grep
- fyers_client.py
- SPEC — Round 2: Address reviewer findings (live-risk fix)

## God Nodes (most connected - your core abstractions)
1. `CupBot` - 60 edges
2. `align_tick()` - 41 edges
3. `Ledger` - 41 edges
4. `PaperBroker` - 39 edges
5. `FyersClient` - 35 edges
6. `LiveBroker` - 34 edges
7. `Tracker` - 26 edges
8. `FyersError` - 25 edges
9. `validate_order()` - 24 edges
10. `nse()` - 21 edges

## Surprising Connections (you probably didn't know these)
- `4. Note on Cron / Prompt Line Update (Not Edited in Production)` --references--> `error()`  [INFERRED]
  docs/handoff/task-182.md → notify.py
- `6. TOTP auto-login (`auth.py`)` --references--> `get_token_totp()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → auth.py
- `5. What is verified vs. NOT verified against real Fyers` --references--> `status()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → auth_ui.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `_cancel_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `_mutator_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py

## Import Cycles
- None detected.

## Communities (64 total, 14 thin omitted)

### Community 0 - "CupBot"
Cohesion: 0.14
Nodes (11): _cancel_ok(), CupBot, log(), _mutator_ok(), 3. Two reconciliation nets, and why both matter, 4. Catch-and-alert instead of raise-and-abort, 2. Where everything is (file map), 3.7 A modify/sell/cancel failure used to fail *silently* (+3 more)

### Community 1 - "test_intraday_signal.py"
Cohesion: 0.06
Nodes (29): compute_net_pnl(), detect_signal(), _exit(), initial_stop(), sample_prior_resistance(), simulate_exits(), PaperTracker, PaperTrade (+21 more)

### Community 3 - "Tracker"
Cohesion: 0.12
Nodes (4): test_gap_up_dedupes_across_cycles_and_does_not_chase_on_pullback(), test_tracker_error_neither_crashes_nor_touches_good_state(), test_tracker_maps_alerts_to_ledger(), Tracker

### Community 4 - "os"
Cohesion: 0.11
Nodes (27): alert_breakeven(), alert_buy(), alert_error(), alert_partial_book(), alert_queue(), alert_sl_hit(), alert_trail_exit(), alert_trail_update() (+19 more)

### Community 5 - "App.jsx"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react, react, react-dom, devDependencies, vite, @vitejs/plugin-react, name (+28 more)

### Community 6 - "LiveBroker"
Cohesion: 0.06
Nodes (23): LiveBroker, 2. `modify_stop_qty`: atomic-with-fallback, 5. What is verified vs. NOT verified against real Fyers, 7. New `.env` knobs from this branch, 8. Test suite map, Live-mode design notes (for whoever/whatever picks this up next — "Hermes"), 3.10 `test_live_order.py` itself had a bug, 3.2 `modify_order` sent a payload Fyers would reject (+15 more)

### Community 7 - "backend/main.py"
Cohesion: 0.10
Nodes (22): _post(), add_position_manually(), add_stock(), AddStockBody, close_position_manually(), ConfigUpdate, get_config(), get_conn() (+14 more)

### Community 8 - "nse_screener.py"
Cohesion: 0.07
Nodes (27): 2. Fix 1 — Nightly Cup Screener Loud Failure & Status Artifact (`nse_screener.py`), A. Clean Zero-Candidate Run (2,364 symbols, 0 errors -> `verdict=OK`, `EXIT_CODE=0`), B. Degraded Run (2,364 symbols, 80 errors = 3.38% -> `verdict=DEGRADED`, `EXIT_CODE=0`), C. All-Fail Run (2,364 symbols, 2,364 errors = 100.00% -> `verdict=FAILED`, `EXIT_CODE=1`), Fix 1 — Real Command Acceptance Output, Summary of Changes, calc_qty(), classify_error() (+19 more)

### Community 9 - "run_paper.py"
Cohesion: 0.06
Nodes (35): BarBuilder, current_bar(), finalize_bar(), new_bar(), update_bar(), atm_strike(), candidate_symbols(), _is_weekly() (+27 more)

### Community 10 - "auth_ui.py"
Cohesion: 0.10
Nodes (17): apply_from_text(), bot_pids(), clear_stale_lock(), extract_code(), restart_bot(), status(), _today(), 1. One-paragraph summary (+9 more)

### Community 11 - "validate_order"
Cohesion: 0.13
Nodes (11): check_duplicate_guard(), check_sl_trigger_direction(), _normalize_side(), validate_order(), test_rule10_duplicate_guard_fail(), test_rule10_duplicate_guard_pass(), test_rule12_sl_trigger_direction_pass_and_fail(), test_strict_unverifiable_surfaces_missing_live_feeds() (+3 more)

### Community 12 - "watchlist_sync.py"
Cohesion: 0.06
Nodes (23): test_rule6_watchlist_sync_excludes_t2t_candidates(), _cand_row(), _SimpleCapsys, _SimpleMonkeypatch, test_budget_refusal_and_arithmetic_reported(), test_dedupe_already_present_symbol_not_added_twice(), test_dry_run_writes_nothing(), test_max_watchlist_cap_enforced() (+15 more)

### Community 13 - "Handler"
Cohesion: 0.26
Nodes (3): Handler, load_watchlist(), pnl_stats()

### Community 14 - "test_round2_live_risk.py"
Cohesion: 0.08
Nodes (29): alert_log(), double(), _bot(), _state(), test_entry_pass_rearms_after_in_flight_order_cancelled(), test_entry_pass_skips_existing_position(), test_entry_pass_skips_open_order(), test_entry_pass_skips_symbol_in_pos_state() (+21 more)

### Community 15 - "FyersError"
Cohesion: 0.16
Nodes (6): 1. Where this came from: two independent fix efforts, merged, FyersError, _ok(), _order_id(), validate_order(), 3.1 Fyers responses were never validated

### Community 18 - "run.py"
Cohesion: 0.26
Nodes (7): _acquire_single_instance(), _configure_stdout(), env(), _funds_preflight(), is_market_hours(), load_watchlist(), main()

### Community 19 - "FyersClient"
Cohesion: 0.13
Nodes (3): main(), FyersClient, test_rule6_fyers_client_hard_refuses_t2t_stops()

### Community 20 - "plain"
Cohesion: 0.14
Nodes (12): plain(), check_freeze_quantity(), check_lot_size(), _extract_fo_underlying(), get_freeze_quantity(), get_lot_size(), is_fo_symbol(), split_freeze_quantity() (+4 more)

### Community 21 - "test_exchange_constraints.py"
Cohesion: 0.15
Nodes (11): check_order_tag(), check_order_value_cap(), check_symbol_format(), check_tick_size(), test_rule11_order_tag_pass_and_fail(), test_rule13_symbol_format_pass_and_fail(), test_rule1_fyers_client_modify_order_aligns_limit_and_stop(), test_rule1_tick_size_fail() (+3 more)

### Community 22 - "test_new_high_detector.py"
Cohesion: 0.16
Nodes (7): _build_bars(), test_end_to_end_detector_writes_own_schema_and_status_artifact(), test_negative_control_close_in_bottom_third(), test_negative_control_low_average_volume(), test_negative_control_low_volume(), test_negative_control_not_a_new_high(), test_positive_cases_ath_and_52w_both_fire()

### Community 23 - "notify.py"
Cohesion: 0.30
Nodes (10): armed(), breakeven(), entry(), error(), exit_(), missed_entry(), partial(), report() (+2 more)

### Community 24 - "Cup Strategy — Malkansview ATH Breakout System"
Cohesion: 0.20
Nodes (9): 1. Configure, 2. Start, 3. Access, Bulk Import, Cup Strategy — Malkansview ATH Breakout System, How it works, Phase 2 (Fyers API integration), Setup in 3 steps (+1 more)

### Community 25 - "GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools"
Cohesion: 0.20
Nodes (9): 1. Smart Stop-loss & Target (replaced legacy Bracket BO / Cover CO), 2. Trailing Stop-Loss (Smart Trail order), 3. TP/SL offsets on a normal/SL-M order, 4. GTT multi-leg (OCO) — `place_gtt_order`, GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools, Mapping to our cup rules (SL 6% · breakeven +10% · partial-½ +20% · trail 10% of high), Open question to Fyers, Recommended next step (Route B) (+1 more)

### Community 26 - "new_high_detector.py"
Cohesion: 0.19
Nodes (9): classify_error(), compute_verdict(), evaluate_bars(), fetch_nse_symbols(), main(), _normalize_history_response(), now_ist(), run_detector() (+1 more)

### Community 27 - "WALKTHROUGH — how this bot works, in plain English"
Cohesion: 0.20
Nodes (9): 1. What the bot does, in one paragraph, 2. The jobs, in the order they run each day, 3. The money rules (the guards that keep you safe), 4. The files that matter, 5. `watchlist.csv` — the most important file to understand, 6. Where to look when something is wrong, 7. Run the tests, 8. Honest limitation: this is a ONE-strategy bot (+1 more)

### Community 28 - "align_tick"
Cohesion: 0.18
Nodes (11): align_tick(), _is_tick_multiple(), test_align_tick_exact_multiples_unchanged(), test_align_tick_nazara_and_lalpathlab(), test_align_tick_overridable_via_env_and_module_constant(), test_align_tick_round_up_and_round_down(), test_align_tick_three_decimal_inputs(), test_nazara_never_reaches_broker_unaligned_and_lalpathlab_unchanged() (+3 more)

### Community 29 - "auth.py"
Cohesion: 0.20
Nodes (5): get_token_totp(), main(), manual_login(), _save_token(), load_env()

### Community 30 - "test_live_fixes.py"
Cohesion: 0.11
Nodes (16): _demo(), PosState, step(), check(), FakeFyers, fixed_price(), open_position(), test_adoption_scope() (+8 more)

### Community 31 - "TPM Rules — TRADING (project-scoped)"
Cohesion: 0.33
Nodes (5): Channel map, Persona, TPM Rules — TRADING (project-scoped), Trading invariants (high-stakes — never violated), Working agreements

### Community 32 - "Running locally without Docker (Windows)"
Cohesion: 0.40
Nodes (4): Notes / differences from the Docker setup, One-time setup (already done), Running locally without Docker (Windows), Start the app (run each in its own terminal)

### Community 33 - "PaperBroker"
Cohesion: 0.12
Nodes (10): _demo(), ScriptedFeed, _today(), PaperBroker, test_normal_in_band_entry_arms_and_fills_without_missed_entry(), test_bot_lifecycle_records_to_ledger(), test_capital_budget_allows_within(), test_capital_budget_blocks_arm_when_breached() (+2 more)

### Community 34 - "test_log_buffering.py"
Cohesion: 0.12
Nodes (4): test_cycle_summary_print_has_explicit_flush(), test_guard_degrades_safely_without_reconfigure(), test_main_configures_line_buffering_and_logs_immediately(), test_redirected_file_stdout_flushes_immediately_in_process()

### Community 35 - "test_gap_handling.py"
Cohesion: 0.18
Nodes (5): _state(), test_gap_down_open_position_market_sells_full_remaining_qty_without_rearming_stop(), test_gap_down_with_stale_stop_id_clears_and_market_sells_without_rearm(), test_gap_up_records_missed_entry_and_alerts_once(), test_notify_missed_entry_message_states_symbol_trigger_and_price()

### Community 36 - "fyers_daily_auth.py"
Cohesion: 0.28
Nodes (10): apply_auth_code(), fresh(), load_env(), login_url(), main(), refresh_token(), _save_token(), today() (+2 more)

### Community 43 - "Ledger"
Cohesion: 0.19
Nodes (5): Ledger, test_duplicate_status_is_idempotent(), test_ledger_upsert_and_report(), test_report_flags_awaiting_ready_and_cap_full(), test_report_pre_trade_split_by_price()

### Community 44 - "test_round3_live_risk.py"
Cohesion: 0.23
Nodes (10): LiveOrderError, _bot(), _state(), test_cancel_failure_during_gone_keeps_orphan_and_alerts(), test_cancel_failure_orphan_retried_next_cycle(), test_entry_failure_does_not_starve_exit_or_heal(), test_market_sell_none_result_in_fallback_exit_alerts(), test_modify_stop_none_result_alerts_and_marks_stop_missing() (+2 more)

### Community 45 - "totp_login"
Cohesion: 0.18
Nodes (7): totp_login(), _totp_now(), TotpLoginError, 6. TOTP auto-login (`auth.py`), 4.5 TOTP auto-login — read this before turning it on, 4. Configuration — what's new in `.env`, _ensure_fresh_token()

### Community 46 - "_mock_client"
Cohesion: 0.17
Nodes (6): _mock_client(), test_preflight_advisory_violation_warns_and_still_sends(), test_preflight_happy_path_valid_orders_pass_untouched(), test_preflight_hard_block_rules_each_raise_with_rule_named(), test_preflight_multiple_violations_reports_all_of_them(), test_preflight_wiring_every_order_method_calls_validate_order_before_http()

### Community 47 - "FakeFyersClient"
Cohesion: 0.19
Nodes (3): FakeFyersClient, test_live_broker_aligns_all_stop_methods(), test_live_broker_modify_stop_qty_fallback_aligns_stop()

### Community 48 - "nse"
Cohesion: 0.24
Nodes (5): nse(), main(), show(), main(), show()

### Community 50 - "exchange_constraints.py"
Cohesion: 0.23
Nodes (7): check_market_hours(), check_outgoing_price_paths(), main(), _to_ist(), test_rule1_every_outgoing_price_path_uses_align_tick(), test_rule9_market_hours_fail(), test_rule9_market_hours_pass()

### Community 51 - "is_t2t_symbol"
Cohesion: 0.40
Nodes (4): is_t2t_symbol(), check_t2t_series(), test_rule6_t2t_series_fail(), test_rule6_t2t_series_pass()

### Community 52 - "SPEC — Round 3: Close remaining live-risk findings"
Cohesion: 0.29
Nodes (6): Constraints (unchanged), Deliverables in final reply, R3-1 (CRITICAL, NEW-1): `_reconcile_qty` MUST cancel/modify the old stop before re-placing — never stack sell-stops., R3-3 (from finding #4): `_cancel_tolerant` must NOT silently swallow a failed cancel during gone-cleanup., R3-4 (from finding #7): treat `None` as FAILURE for LIVE mutators (cancel/market_sell/modify_stop)., SPEC — Round 3: Close remaining live-risk findings

### Community 54 - "1. Graphify Evidence & Code Citations"
Cohesion: 0.20
Nodes (8): 1. Graphify Evidence & Code Citations, 3. Fix 2 — Separate Alert-Only New-High + Volume Detector (`new_high_detector.py`), 4. Note on Cron / Prompt Line Update (Not Edited in Production), A. Positive Fixtures (`POS_ATH`, `POS_52W`) & Per-Clause Negative Controls (`NEG_LOW_VOL`, `NEG_BOT_THIRD`, `NEG_LOW_AVG_VOL`, `NEG_NOT_HIGH`), B. Proof It Places No Orders (AST Import Audit of `new_high_detector.py`), Fix 2 — Real Command Acceptance Output, Handoff — Task 182: Nightly Screener Loud-Failure Verdict & Separate Alert-Only New-High Detector, Summary of Design & Explicit Fyers Market-Data Capability Note

### Community 56 - "check_price_band"
Cohesion: 0.40
Nodes (4): check_price_band(), compute_price_band(), test_rule4_price_band_fail(), test_rule4_price_band_pass()

### Community 57 - "check_validity"
Cohesion: 0.40
Nodes (4): check_validity(), will_stop_survive_overnight(), test_rule7_validity_fail(), test_rule7_validity_pass()

### Community 58 - "check_product_type"
Cohesion: 0.40
Nodes (4): check_product_type(), describe_product_type(), test_rule8_product_type_fail(), test_rule8_product_type_pass()

### Community 60 - "AGENTS.md — read this first: start with the graph, not grep"
Cohesion: 0.40
Nodes (4): AGENTS.md — read this first: start with the graph, not grep, Human-readable orientation, Safety rules for this repo — LIVE MONEY, Your first move in this repo

### Community 61 - "fyers_client.py"
Cohesion: 0.16
Nodes (4): _now_ist(), _resolve_now(), classify_violations(), get_violation_rule()

### Community 63 - "SPEC — Round 2: Address reviewer findings (live-risk fix)"
Cohesion: 0.40
Nodes (4): Constraints (unchanged), Deliverables in final reply, MAJOR fixes, SPEC — Round 2: Address reviewer findings (live-risk fix)

## Knowledge Gaps
- **70 isolated node(s):** `name`, `version`, `type`, `dev`, `build` (+65 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 427 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CupBot` connect `CupBot` to `PaperBroker`, `Tracker`, `test_gap_handling.py`, `auth_ui.py`, `Ledger`, `test_round3_live_risk.py`, `test_round2_live_risk.py`, `run.py`, `1. Graphify Evidence & Code Citations`, `align_tick`, `test_live_fixes.py`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Why does `Ledger` connect `Ledger` to `PaperBroker`, `test_gap_handling.py`, `Tracker`, `totp_login`, `._conn`, `run.py`, `test_dashboard_exposes_missed_entries_in_payload_and_html`, `dashboard.py`, `ledger.py`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Why does `align_tick()` connect `align_tick` to `CupBot`, `PaperBroker`, `._save`, `LiveBroker`, `nse_screener.py`, `watchlist_sync.py`, `FyersError`, `exchange_constraints.py`, `test_exchange_constraints.py`, `1. Graphify Evidence & Code Citations`, `check_price_band`, `fyers_client.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `CupBot` (e.g. with `Tracker` and `1. Graphify Evidence & Code Citations`) actually correct?**
  _`CupBot` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `Ledger` (e.g. with `App` and `Tracker`) actually correct?**
  _`Ledger` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 3 inferred relationships involving `PaperBroker` (e.g. with `1. Graphify Evidence & Code Citations` and `2. Where everything is (file map)`) actually correct?**
  _`PaperBroker` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `FyersClient` (e.g. with `main()` and `1. Graphify Evidence & Code Citations`) actually correct?**
  _`FyersClient` has 11 INFERRED edges - model-reasoned connections that need verification._