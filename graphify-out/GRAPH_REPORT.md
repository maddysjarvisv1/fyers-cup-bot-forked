# Graph Report - task-28  (2026-10-16)

## Corpus Check
- 78 files · ~64,798 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 7, .example 2, .csv 2)

## Summary
- 1076 nodes · 2260 edges · 69 communities (53 shown, 16 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 116 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d0c53cc8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ._exit_pass
- test_intraday_signal.py
- test_live_fixes.py
- Ledger
- scanner.py
- App.jsx
- .feed
- backend/main.py
- run_paper.py
- symbols.py
- auth_ui.py
- auth.py
- test_watchlist_sync.py
- FyersError
- test_round2_live_risk.py
- fyers_daily_auth.py
- LiveBrokerDouble
- align_tick
- run.py
- FyersClient
- load_watchlist
- LiveBroker
- 3. What was actually broken, and what fixed it
- notify.py
- Cup Strategy — Malkansview ATH Breakout System
- GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools
- test_exchange_constraints.py
- WALKTHROUGH — how this bot works, in plain English
- validate_order
- test_live_entry_guard.py
- watchlist_sync.py
- TPM Rules — TRADING (project-scoped)
- Running locally without Docker (Windows)
- SPEC — Round 2: Address reviewer findings (live-risk fix)
- test_log_buffering.py
- bot.py
- test_tick_alignment.py
- test_order_layer_contract.py
- StatefulGttOrderStore
- test_round3_live_risk.py
- FakeFyersClient
- fyers_client.py
- exchange_constraints.py
- _mock_client
- CupBot
- check_product_type
- pytest
- sys
- cup-bot — lean Fyers ATH cup-breakout bot
- Live-mode design notes (for whoever/whatever picks this up next — "Hermes")
- LiveOrderError
- nse
- get_lot_size
- check_freeze_quantity
- cup_sl_engine.py
- test_live_reconciliation.py
- check_price_band
- check_validity
- SPEC — Round 3: Close remaining live-risk findings
- test_screener_liquidity_filter
- _SimpleMonkeypatch
- _SimpleCapsys

## God Nodes (most connected - your core abstractions)
1. `CupBot` - 52 edges
2. `align_tick()` - 49 edges
3. `LiveBroker` - 44 edges
4. `PaperBroker` - 40 edges
5. `FyersClient` - 39 edges
6. `Ledger` - 32 edges
7. `FyersError` - 26 edges
8. `validate_order()` - 24 edges
9. `main()` - 20 edges
10. `nse()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `5. What is verified vs. NOT verified against real Fyers` --references--> `status()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → auth_ui.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `_cancel_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `_mutator_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `4. Catch-and-alert instead of raise-and-abort` --references--> `_mutator_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `LiveBroker`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → broker.py

## Import Cycles
- None detected.

## Communities (69 total, 16 thin omitted)

### Community 0 - "._exit_pass"
Cohesion: 0.26
Nodes (9): _cancel_ok(), log(), 3. Two reconciliation nets, and why both matter, 4. Catch-and-alert instead of raise-and-abort, 2. Where everything is (file map), 3.7 A modify/sell/cancel failure used to fail *silently*, CRITICAL fixes (each = failing test first), R3-1 (CRITICAL, NEW-1): `_reconcile_qty` MUST cancel/modify the old stop before re-placing — never stack sell-stops. (+1 more)

### Community 1 - "test_intraday_signal.py"
Cohesion: 0.06
Nodes (29): compute_net_pnl(), detect_signal(), _exit(), initial_stop(), sample_prior_resistance(), simulate_exits(), PaperTracker, PaperTrade (+21 more)

### Community 2 - "test_live_fixes.py"
Cohesion: 0.16
Nodes (13): check(), FakeFyers, fixed_price(), open_position(), test_adoption_scope(), test_day_roll(), test_engine_untouched(), test_fallback_exit() (+5 more)

### Community 3 - "Ledger"
Cohesion: 0.05
Nodes (14): App, Handler, load_watchlist(), main(), pnl_stats(), Ledger, _now(), test_duplicate_status_is_idempotent() (+6 more)

### Community 4 - "scanner.py"
Cohesion: 0.08
Nodes (32): alert_breakeven(), alert_buy(), alert_error(), alert_partial_book(), alert_queue(), alert_sl_hit(), alert_trail_exit(), alert_trail_update() (+24 more)

### Community 5 - "App.jsx"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react, react, react-dom, devDependencies, vite, @vitejs/plugin-react, name (+28 more)

### Community 7 - "backend/main.py"
Cohesion: 0.10
Nodes (22): _post(), add_position_manually(), add_stock(), AddStockBody, close_position_manually(), ConfigUpdate, get_config(), get_conn() (+14 more)

### Community 8 - "run_paper.py"
Cohesion: 0.10
Nodes (17): BarBuilder, current_bar(), finalize_bar(), new_bar(), update_bar(), build_track_symbols(), is_market_hours(), main() (+9 more)

### Community 9 - "symbols.py"
Cohesion: 0.12
Nodes (18): atm_strike(), candidate_symbols(), _is_weekly(), month_code_3(), month_letter(), monthly_symbol(), next_week_days(), resolve_atm_symbols() (+10 more)

### Community 10 - "auth_ui.py"
Cohesion: 0.07
Nodes (23): apply_from_text(), bot_pids(), clear_stale_lock(), extract_code(), restart_bot(), status(), _today(), 1. Executive Summary of Empirical Findings (and Disproven Assumptions) (+15 more)

### Community 11 - "auth.py"
Cohesion: 0.13
Nodes (11): get_token_totp(), main(), manual_login(), _save_token(), totp_login(), _totp_now(), TotpLoginError, 6. TOTP auto-login (`auth.py`) (+3 more)

### Community 12 - "test_watchlist_sync.py"
Cohesion: 0.15
Nodes (8): _cand_row(), test_budget_refusal_and_arithmetic_reported(), test_dedupe_already_present_symbol_not_added_twice(), test_dry_run_writes_nothing(), test_max_watchlist_cap_enforced(), test_no_trailing_newline_handled_correctly(), test_self_validate_restores_backup_on_load_error(), main()

### Community 13 - "FyersError"
Cohesion: 0.13
Nodes (8): 1. Where this came from: two independent fix efforts, merged, _alert_broker_failure(), FyersError, is_t2t_symbol(), _ok(), _order_id(), validate_order(), 3.1 Fyers responses were never validated

### Community 14 - "test_round2_live_risk.py"
Cohesion: 0.21
Nodes (16): _bot(), _state(), test_buy_stop_failure_does_not_block_or_alert_armed(), test_exit_pnl_uses_qty_remaining_after_partial(), test_foreign_position_gets_no_sell_stop(), test_gone_position_requires_confirmation_then_cancels_stop(), test_in_flight_rearms_after_order_cancelled(), test_live_place_sell_stop_none_is_failure() (+8 more)

### Community 15 - "fyers_daily_auth.py"
Cohesion: 0.21
Nodes (10): apply_auth_code(), fresh(), load_env(), login_url(), main(), refresh_token(), _save_token(), today() (+2 more)

### Community 17 - "align_tick"
Cohesion: 0.14
Nodes (4): align_tick(), _now(), PaperBroker, _today()

### Community 18 - "run.py"
Cohesion: 0.26
Nodes (7): load_env(), _acquire_single_instance(), _configure_stdout(), env(), _funds_preflight(), is_market_hours(), main()

### Community 19 - "FyersClient"
Cohesion: 0.12
Nodes (3): main(), FyersClient, test_rule6_fyers_client_hard_refuses_t2t_stops()

### Community 20 - "load_watchlist"
Cohesion: 0.33
Nodes (5): AGENTS.md — read this first: start with the graph, not grep, Human-readable orientation, Safety rules for this repo — LIVE MONEY, Your first move in this repo, load_watchlist()

### Community 22 - "3. What was actually broken, and what fixed it"
Cohesion: 0.12
Nodes (18): 1. One-paragraph summary, 3.10 `test_live_order.py` itself had a bug, 3.2 `modify_order` sent a payload Fyers would reject, 3.3 Naive local time broke day-roll logic, 3.5 Resizing a resting stop had no safe design, 3.6 A cancelled stop with unchanged quantity was invisible, 3.8 Manual daily browser login, 3.9 `run.py` had no position cap, no funds check, no T2T guard (+10 more)

### Community 23 - "notify.py"
Cohesion: 0.33
Nodes (9): armed(), breakeven(), entry(), error(), exit_(), partial(), report(), send() (+1 more)

### Community 24 - "Cup Strategy — Malkansview ATH Breakout System"
Cohesion: 0.20
Nodes (9): 1. Configure, 2. Start, 3. Access, Bulk Import, Cup Strategy — Malkansview ATH Breakout System, How it works, Phase 2 (Fyers API integration), Setup in 3 steps (+1 more)

### Community 25 - "GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools"
Cohesion: 0.20
Nodes (9): 1. Smart Stop-loss & Target (replaced legacy Bracket BO / Cover CO), 2. Trailing Stop-Loss (Smart Trail order), 3. TP/SL offsets on a normal/SL-M order, 4. GTT multi-leg (OCO) — `place_gtt_order`, GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools, Mapping to our cup rules (SL 6% · breakeven +10% · partial-½ +20% · trail 10% of high), Open question to Fyers, Recommended next step (Route B) (+1 more)

### Community 26 - "test_exchange_constraints.py"
Cohesion: 0.13
Nodes (14): check_order_tag(), check_order_value_cap(), check_symbol_format(), check_t2t_series(), check_tick_size(), test_rule11_order_tag_pass_and_fail(), test_rule13_symbol_format_pass_and_fail(), test_rule1_fyers_client_modify_order_aligns_limit_and_stop() (+6 more)

### Community 27 - "WALKTHROUGH — how this bot works, in plain English"
Cohesion: 0.20
Nodes (9): 1. What the bot does, in one paragraph, 2. The jobs, in the order they run each day, 3. The money rules (the guards that keep you safe), 4. The files that matter, 5. `watchlist.csv` — the most important file to understand, 6. Where to look when something is wrong, 7. Run the tests, 8. Honest limitation: this is a ONE-strategy bot (+1 more)

### Community 28 - "validate_order"
Cohesion: 0.13
Nodes (11): check_duplicate_guard(), check_sl_trigger_direction(), _normalize_side(), validate_order(), test_rule10_duplicate_guard_fail(), test_rule10_duplicate_guard_pass(), test_rule12_sl_trigger_direction_pass_and_fail(), test_strict_unverifiable_surfaces_missing_live_feeds() (+3 more)

### Community 29 - "test_live_entry_guard.py"
Cohesion: 0.43
Nodes (6): _bot(), _state(), test_entry_pass_rearms_after_in_flight_order_cancelled(), test_entry_pass_skips_existing_position(), test_entry_pass_skips_open_order(), test_entry_pass_skips_symbol_in_pos_state()

### Community 30 - "watchlist_sync.py"
Cohesion: 0.16
Nodes (11): test_rule6_watchlist_sync_excludes_t2t_candidates(), test_watchlist_sync_aligns_trigger_and_rim(), _build_watchlist_csv(), _load_env_file(), _print_summary(), _read_existing_watchlist(), _read_screener_candidates(), resolve_capital_budget() (+3 more)

### Community 31 - "TPM Rules — TRADING (project-scoped)"
Cohesion: 0.33
Nodes (5): Channel map, Persona, TPM Rules — TRADING (project-scoped), Trading invariants (high-stakes — never violated), Working agreements

### Community 32 - "Running locally without Docker (Windows)"
Cohesion: 0.40
Nodes (4): Notes / differences from the Docker setup, One-time setup (already done), Running locally without Docker (Windows), Start the app (run each in its own terminal)

### Community 33 - "SPEC — Round 2: Address reviewer findings (live-risk fix)"
Cohesion: 0.40
Nodes (4): Constraints (unchanged), Deliverables in final reply, MAJOR fixes, SPEC — Round 2: Address reviewer findings (live-risk fix)

### Community 34 - "test_log_buffering.py"
Cohesion: 0.12
Nodes (4): test_cycle_summary_print_has_explicit_flush(), test_guard_degrades_safely_without_reconfigure(), test_main_configures_line_buffering_and_logs_immediately(), test_redirected_file_stdout_flushes_immediately_in_process()

### Community 35 - "bot.py"
Cohesion: 0.18
Nodes (6): _demo(), ScriptedFeed, test_bot_lifecycle_records_to_ledger(), test_capital_budget_allows_within(), test_capital_budget_blocks_arm_when_breached(), test_paper_lifecycle_regression()

### Community 36 - "test_tick_alignment.py"
Cohesion: 0.19
Nodes (10): _is_tick_multiple(), test_align_tick_exact_multiples_unchanged(), test_align_tick_nazara_and_lalpathlab(), test_align_tick_overridable_via_env_and_module_constant(), test_align_tick_round_up_and_round_down(), test_align_tick_three_decimal_inputs(), test_nazara_never_reaches_broker_unaligned_and_lalpathlab_unchanged(), test_paper_broker_aligns_all_stop_methods() (+2 more)

### Community 43 - "test_order_layer_contract.py"
Cohesion: 0.21
Nodes (5): _mock_client(), test_gtt_payload_sets_positive_tick_aligned_leg1_price_and_rejects_zero(), test_gtt_rejection_and_invalid_validity_raise_and_alert_never_fallback_to_day(), test_live_broker_feed_recognizes_mpp_type4_stop_fills_and_alerts_status5_rejections(), test_live_broker_gtt_protective_stop_and_gtt_orderbook_schema_and_day_roll()

### Community 45 - "test_round3_live_risk.py"
Cohesion: 0.31
Nodes (9): _bot(), _state(), test_cancel_failure_during_gone_keeps_orphan_and_alerts(), test_cancel_failure_orphan_retried_next_cycle(), test_entry_failure_does_not_starve_exit_or_heal(), test_market_sell_none_result_in_fallback_exit_alerts(), test_modify_stop_none_result_alerts_and_marks_stop_missing(), test_reconcile_qty_cancel_failure_does_not_stack_and_alerts() (+1 more)

### Community 46 - "FakeFyersClient"
Cohesion: 0.19
Nodes (3): FakeFyersClient, test_live_broker_aligns_all_stop_methods(), test_live_broker_modify_stop_qty_fallback_aligns_stop()

### Community 47 - "fyers_client.py"
Cohesion: 0.23
Nodes (4): _now_ist(), _resolve_now(), classify_violations(), get_violation_rule()

### Community 48 - "exchange_constraints.py"
Cohesion: 0.23
Nodes (7): check_market_hours(), check_outgoing_price_paths(), main(), _to_ist(), test_rule1_every_outgoing_price_path_uses_align_tick(), test_rule9_market_hours_fail(), test_rule9_market_hours_pass()

### Community 49 - "_mock_client"
Cohesion: 0.17
Nodes (6): _mock_client(), test_preflight_advisory_violation_warns_and_still_sends(), test_preflight_happy_path_valid_orders_pass_untouched(), test_preflight_hard_block_rules_each_raise_with_rule_named(), test_preflight_multiple_violations_reports_all_of_them(), test_preflight_wiring_every_order_method_calls_validate_order_before_http()

### Community 51 - "check_product_type"
Cohesion: 0.22
Nodes (6): check_product_type(), describe_product_type(), _extract_fo_underlying(), is_fo_symbol(), test_rule8_product_type_fail(), test_rule8_product_type_pass()

### Community 54 - "cup-bot — lean Fyers ATH cup-breakout bot"
Cohesion: 0.22
Nodes (8): cup-bot — lean Fyers ATH cup-breakout bot, Daily run, Docker, Files, Modes (in `.env`), Security, Setup, Strategy

### Community 55 - "Live-mode design notes (for whoever/whatever picks this up next — "Hermes")"
Cohesion: 0.25
Nodes (5): _today(), 2. `modify_stop_qty`: atomic-with-fallback, 7. New `.env` knobs from this branch, 8. Test suite map, Live-mode design notes (for whoever/whatever picks this up next — "Hermes")

### Community 56 - "LiveOrderError"
Cohesion: 0.25
Nodes (3): LiveOrderError, _mutator_ok(), test_mutator_ok_and_cancel_ok_are_mode_aware()

### Community 57 - "nse"
Cohesion: 0.32
Nodes (3): nse(), main(), show()

### Community 58 - "get_lot_size"
Cohesion: 0.29
Nodes (5): plain(), check_lot_size(), get_lot_size(), test_rule2_lot_size_fail(), test_rule2_lot_size_pass()

### Community 59 - "check_freeze_quantity"
Cohesion: 0.36
Nodes (5): check_freeze_quantity(), get_freeze_quantity(), split_freeze_quantity(), test_rule3_freeze_quantity_fail(), test_rule3_freeze_quantity_pass_and_split()

### Community 60 - "cup_sl_engine.py"
Cohesion: 0.43
Nodes (3): _demo(), PosState, step()

### Community 61 - "test_live_reconciliation.py"
Cohesion: 0.52
Nodes (5): _bot(), _state(), test_live_reconcile_does_not_duplicate_sell_stop(), test_live_reconcile_gone_position_cleans_up_no_phantom_sell_stop(), test_live_reconcile_new_position_creates_pos_state_and_sell_stop()

### Community 62 - "check_price_band"
Cohesion: 0.40
Nodes (4): check_price_band(), compute_price_band(), test_rule4_price_band_fail(), test_rule4_price_band_pass()

### Community 63 - "check_validity"
Cohesion: 0.40
Nodes (4): check_validity(), will_stop_survive_overnight(), test_rule7_validity_fail(), test_rule7_validity_pass()

### Community 64 - "SPEC — Round 3: Close remaining live-risk findings"
Cohesion: 0.33
Nodes (5): Constraints (unchanged), Deliverables in final reply, R3-3 (from finding #4): `_cancel_tolerant` must NOT silently swallow a failed cancel during gone-cleanup., R3-4 (from finding #7): treat `None` as FAILURE for LIVE mutators (cancel/market_sell/modify_stop)., SPEC — Round 3: Close remaining live-risk findings

### Community 65 - "test_screener_liquidity_filter"
Cohesion: 0.50
Nodes (3): test_screener_liquidity_filter(), history(), _make_df()

## Knowledge Gaps
- **75 isolated node(s):** `name`, `version`, `type`, `dev`, `build` (+70 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 402 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LiveBroker` connect `LiveBroker` to `._exit_pass`, `test_live_fixes.py`, `scanner.py`, `test_tick_alignment.py`, `.feed`, `test_order_layer_contract.py`, `StatefulGttOrderStore`, `FyersError`, `FakeFyersClient`, `align_tick`, `run.py`, `cup-bot — lean Fyers ATH cup-breakout bot`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Why does `CupBot` connect `CupBot` to `._exit_pass`, `test_live_fixes.py`, `bot.py`, `Ledger`, `test_tick_alignment.py`, `test_order_layer_contract.py`, `test_round3_live_risk.py`, `test_round2_live_risk.py`, `run.py`, `test_live_reconciliation.py`, `3. What was actually broken, and what fixed it`, `Live-mode design notes (for whoever/whatever picks this up next — "Hermes")`, `LiveOrderError`, `test_live_entry_guard.py`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._
- **Why does `Ledger` connect `Ledger` to `run.py`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `LiveBroker` (e.g. with `1. Where this came from: two independent fix efforts, merged` and `4. Catch-and-alert instead of raise-and-abort`) actually correct?**
  _`LiveBroker` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `PaperBroker` (e.g. with `2. Where everything is (file map)` and `Files`) actually correct?**
  _`PaperBroker` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `FyersClient` (e.g. with `main()` and `main()`) actually correct?**
  _`FyersClient` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `name`, `version`, `type` to the rest of the system?**
  _75 weakly-connected nodes found - possible documentation gaps or missing edges._