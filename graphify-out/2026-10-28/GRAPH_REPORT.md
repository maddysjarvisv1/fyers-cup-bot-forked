# Graph Report - fyers-cup-bot-forked  (2026-10-17)

## Corpus Check
- 77 files · ~59,849 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: (none) 6, .example 2, .csv 2)

## Summary
- 1041 nodes · 2175 edges · 63 communities (46 shown, 17 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 109 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `08021574`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- CupBot
- test_intraday_signal.py
- PaperBroker
- Tracker
- scanner.py
- App.jsx
- LiveBroker
- backend/main.py
- test_intraday_bars.py
- symbols.py
- auth_ui.py
- test_exchange_constraints.py
- test_watchlist_sync.py
- dashboard.py
- test_round2_live_risk.py
- fyers_client.py
- LiveBrokerDouble
- ._conn
- run.py
- FyersClient
- exchange_constraints.py
- FakeFyers
- PaperTracker
- notify.py
- Cup Strategy — Malkansview ATH Breakout System
- GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools
- watchlist_sync.py
- WALKTHROUGH — how this bot works, in plain English
- align_tick
- test_live_entry_guard.py
- test_live_fixes.py
- TPM Rules — TRADING (project-scoped)
- Running locally without Docker (Windows)
- test_ledger_tracking.py
- test_log_buffering.py
- test_gap_handling.py
- bot.py
- Ledger
- test_round3_live_risk.py
- ._exit_pass
- _mock_client
- FakeFyersClient
- sys
- test_dashboard_exposes_missed_entries_in_payload_and_html
- cup-bot — lean Fyers ATH cup-breakout bot
- is_t2t_symbol
- SPEC — Round 3: Close remaining live-risk findings
- test_live_reconciliation.py
- _SimpleMonkeypatch
- _mutator_ok
- check_price_band
- check_validity
- LiveOrderError
- ledger.py
- test_screener_liquidity_filter

## God Nodes (most connected - your core abstractions)
1. `CupBot` - 59 edges
2. `Ledger` - 41 edges
3. `align_tick()` - 40 edges
4. `PaperBroker` - 38 edges
5. `LiveBroker` - 33 edges
6. `FyersClient` - 31 edges
7. `Tracker` - 26 edges
8. `validate_order()` - 24 edges
9. `main()` - 20 edges
10. `LiveBrokerDouble` - 19 edges

## Surprising Connections (you probably didn't know these)
- `5. What is verified vs. NOT verified against real Fyers` --references--> `status()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → auth_ui.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `_cancel_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `_mutator_ok()`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → bot.py
- `1. Where this came from: two independent fix efforts, merged` --references--> `LiveBroker`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → broker.py
- `4. Catch-and-alert instead of raise-and-abort` --references--> `LiveBroker`  [INFERRED]
  docs/LIVE_MODE_DESIGN.md → broker.py

## Import Cycles
- None detected.

## Communities (63 total, 17 thin omitted)

### Community 0 - "CupBot"
Cohesion: 0.22
Nodes (3): CupBot, _demo(), log()

### Community 1 - "test_intraday_signal.py"
Cohesion: 0.10
Nodes (21): compute_net_pnl(), detect_signal(), _exit(), initial_stop(), sample_prior_resistance(), simulate_exits(), PaperTrade, _bar() (+13 more)

### Community 2 - "PaperBroker"
Cohesion: 0.16
Nodes (3): _now(), PaperBroker, _today()

### Community 3 - "Tracker"
Cohesion: 0.12
Nodes (3): test_gap_up_dedupes_across_cycles_and_does_not_chase_on_pullback(), test_normal_in_band_entry_arms_and_fills_without_missed_entry(), Tracker

### Community 4 - "scanner.py"
Cohesion: 0.05
Nodes (47): alert_breakeven(), alert_buy(), alert_error(), alert_partial_book(), alert_queue(), alert_sl_hit(), alert_trail_exit(), alert_trail_update() (+39 more)

### Community 5 - "App.jsx"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react, react, react-dom, devDependencies, vite, @vitejs/plugin-react, name (+28 more)

### Community 7 - "backend/main.py"
Cohesion: 0.06
Nodes (33): get_token_totp(), main(), manual_login(), _post(), _save_token(), totp_login(), _totp_now(), TotpLoginError (+25 more)

### Community 8 - "test_intraday_bars.py"
Cohesion: 0.13
Nodes (12): BarBuilder, current_bar(), finalize_bar(), new_bar(), update_bar(), test_builds_rolling_5min_bar_and_finalizes_on_slot_roll(), test_current_bar_survives_after_roll(), test_finalize_bar_marks_finalized() (+4 more)

### Community 9 - "symbols.py"
Cohesion: 0.12
Nodes (18): atm_strike(), candidate_symbols(), _is_weekly(), month_code_3(), month_letter(), monthly_symbol(), next_week_days(), resolve_atm_symbols() (+10 more)

### Community 10 - "auth_ui.py"
Cohesion: 0.10
Nodes (17): apply_from_text(), bot_pids(), clear_stale_lock(), extract_code(), restart_bot(), status(), _today(), 1. One-paragraph summary (+9 more)

### Community 11 - "test_exchange_constraints.py"
Cohesion: 0.08
Nodes (27): check_duplicate_guard(), check_order_tag(), check_order_value_cap(), check_product_type(), check_sl_trigger_direction(), check_symbol_format(), check_tick_size(), describe_product_type() (+19 more)

### Community 12 - "test_watchlist_sync.py"
Cohesion: 0.11
Nodes (13): AGENTS.md — read this first: start with the graph, not grep, Human-readable orientation, Safety rules for this repo — LIVE MONEY, Your first move in this repo, load_watchlist(), _cand_row(), test_budget_refusal_and_arithmetic_reported(), test_dedupe_already_present_symbol_not_added_twice() (+5 more)

### Community 13 - "dashboard.py"
Cohesion: 0.15
Nodes (3): Handler, load_watchlist(), pnl_stats()

### Community 14 - "test_round2_live_risk.py"
Cohesion: 0.21
Nodes (16): _bot(), _state(), test_buy_stop_failure_does_not_block_or_alert_armed(), test_exit_pnl_uses_qty_remaining_after_partial(), test_foreign_position_gets_no_sell_stop(), test_gone_position_requires_confirmation_then_cancels_stop(), test_in_flight_rearms_after_order_cancelled(), test_live_place_sell_stop_none_is_failure() (+8 more)

### Community 15 - "fyers_client.py"
Cohesion: 0.11
Nodes (10): 1. Where this came from: two independent fix efforts, merged, FyersError, _now_ist(), _ok(), _order_id(), _resolve_now(), validate_order(), 3.1 Fyers responses were never validated (+2 more)

### Community 18 - "run.py"
Cohesion: 0.26
Nodes (7): load_env(), _acquire_single_instance(), _configure_stdout(), env(), _funds_preflight(), is_market_hours(), main()

### Community 19 - "FyersClient"
Cohesion: 0.11
Nodes (7): main(), FyersClient, nse(), main(), show(), main(), show()

### Community 20 - "exchange_constraints.py"
Cohesion: 0.11
Nodes (18): check_freeze_quantity(), check_lot_size(), check_market_hours(), check_outgoing_price_paths(), _extract_fo_underlying(), get_freeze_quantity(), get_lot_size(), is_fo_symbol() (+10 more)

### Community 21 - "FakeFyers"
Cohesion: 0.08
Nodes (15): 2. `modify_stop_qty`: atomic-with-fallback, 5. What is verified vs. NOT verified against real Fyers, 7. New `.env` knobs from this branch, 8. Test suite map, Live-mode design notes (for whoever/whatever picks this up next — "Hermes"), 3.10 `test_live_order.py` itself had a bug, 3.2 `modify_order` sent a payload Fyers would reject, 3.3 Naive local time broke day-roll logic (+7 more)

### Community 22 - "PaperTracker"
Cohesion: 0.17
Nodes (8): PaperTracker, write_ledger_line(), _fbar(), test_non_green_bar_no_trade(), test_signal_opens_trade_and_logs_signal(), test_signal_persisted_to_ledger(), test_trade_exit_trail_and_logged(), test_write_ledger_line_appends_jsonl()

### Community 23 - "notify.py"
Cohesion: 0.18
Nodes (14): armed(), breakeven(), entry(), error(), exit_(), missed_entry(), partial(), report() (+6 more)

### Community 24 - "Cup Strategy — Malkansview ATH Breakout System"
Cohesion: 0.20
Nodes (9): 1. Configure, 2. Start, 3. Access, Bulk Import, Cup Strategy — Malkansview ATH Breakout System, How it works, Phase 2 (Fyers API integration), Setup in 3 steps (+1 more)

### Community 25 - "GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools"
Cohesion: 0.20
Nodes (9): 1. Smart Stop-loss & Target (replaced legacy Bracket BO / Cover CO), 2. Trailing Stop-Loss (Smart Trail order), 3. TP/SL offsets on a normal/SL-M order, 4. GTT multi-leg (OCO) — `place_gtt_order`, GTT / Bracket / Trailing Stop-Loss & Profit-Taking — how to use Fyers' inbuilt risk tools, Mapping to our cup rules (SL 6% · breakeven +10% · partial-½ +20% · trail 10% of high), Open question to Fyers, Recommended next step (Route B) (+1 more)

### Community 26 - "watchlist_sync.py"
Cohesion: 0.16
Nodes (11): test_rule6_watchlist_sync_excludes_t2t_candidates(), test_watchlist_sync_aligns_trigger_and_rim(), _build_watchlist_csv(), _load_env_file(), _print_summary(), _read_existing_watchlist(), _read_screener_candidates(), resolve_capital_budget() (+3 more)

### Community 27 - "WALKTHROUGH — how this bot works, in plain English"
Cohesion: 0.20
Nodes (9): 1. What the bot does, in one paragraph, 2. The jobs, in the order they run each day, 3. The money rules (the guards that keep you safe), 4. The files that matter, 5. `watchlist.csv` — the most important file to understand, 6. Where to look when something is wrong, 7. Run the tests, 8. Honest limitation: this is a ONE-strategy bot (+1 more)

### Community 28 - "align_tick"
Cohesion: 0.18
Nodes (12): align_tick(), _is_tick_multiple(), test_align_tick_exact_multiples_unchanged(), test_align_tick_nazara_and_lalpathlab(), test_align_tick_overridable_via_env_and_module_constant(), test_align_tick_round_up_and_round_down(), test_align_tick_three_decimal_inputs(), test_live_broker_aligns_all_stop_methods() (+4 more)

### Community 29 - "test_live_entry_guard.py"
Cohesion: 0.43
Nodes (6): _bot(), _state(), test_entry_pass_rearms_after_in_flight_order_cancelled(), test_entry_pass_skips_existing_position(), test_entry_pass_skips_open_order(), test_entry_pass_skips_symbol_in_pos_state()

### Community 30 - "test_live_fixes.py"
Cohesion: 0.33
Nodes (12): check(), fixed_price(), open_position(), test_adoption_scope(), test_day_roll(), test_engine_untouched(), test_fallback_exit(), test_live_feed() (+4 more)

### Community 31 - "TPM Rules — TRADING (project-scoped)"
Cohesion: 0.33
Nodes (5): Channel map, Persona, TPM Rules — TRADING (project-scoped), Trading invariants (high-stakes — never violated), Working agreements

### Community 32 - "Running locally without Docker (Windows)"
Cohesion: 0.40
Nodes (4): Notes / differences from the Docker setup, One-time setup (already done), Running locally without Docker (Windows), Start the app (run each in its own terminal)

### Community 33 - "test_ledger_tracking.py"
Cohesion: 0.16
Nodes (10): ScriptedFeed, test_bot_lifecycle_records_to_ledger(), test_capital_budget_allows_within(), test_capital_budget_blocks_arm_when_breached(), test_duplicate_status_is_idempotent(), test_ledger_upsert_and_report(), test_report_flags_awaiting_ready_and_cap_full(), test_report_pre_trade_split_by_price() (+2 more)

### Community 34 - "test_log_buffering.py"
Cohesion: 0.13
Nodes (4): test_cycle_summary_print_has_explicit_flush(), test_guard_degrades_safely_without_reconfigure(), test_main_configures_line_buffering_and_logs_immediately(), test_redirected_file_stdout_flushes_immediately_in_process()

### Community 35 - "test_gap_handling.py"
Cohesion: 0.16
Nodes (5): _state(), test_gap_down_open_position_market_sells_full_remaining_qty_without_rearming_stop(), test_gap_down_with_stale_stop_id_clears_and_market_sells_without_rearm(), test_gap_up_records_missed_entry_and_alerts_once(), test_notify_missed_entry_message_states_symbol_trigger_and_price()

### Community 36 - "bot.py"
Cohesion: 0.19
Nodes (5): _today(), _demo(), PosState, step(), test_paper_lifecycle_regression()

### Community 44 - "test_round3_live_risk.py"
Cohesion: 0.31
Nodes (9): _bot(), _state(), test_cancel_failure_during_gone_keeps_orphan_and_alerts(), test_cancel_failure_orphan_retried_next_cycle(), test_entry_failure_does_not_starve_exit_or_heal(), test_market_sell_none_result_in_fallback_exit_alerts(), test_modify_stop_none_result_alerts_and_marks_stop_missing(), test_reconcile_qty_cancel_failure_does_not_stack_and_alerts() (+1 more)

### Community 45 - "._exit_pass"
Cohesion: 0.35
Nodes (4): 3. Two reconciliation nets, and why both matter, 2. Where everything is (file map), CRITICAL fixes (each = failing test first), R3-2 (CRITICAL, NEW-3): an entry-side failure must NOT starve exit management / the heal.

### Community 46 - "_mock_client"
Cohesion: 0.17
Nodes (6): _mock_client(), test_preflight_advisory_violation_warns_and_still_sends(), test_preflight_happy_path_valid_orders_pass_untouched(), test_preflight_hard_block_rules_each_raise_with_rule_named(), test_preflight_multiple_violations_reports_all_of_them(), test_preflight_wiring_every_order_method_calls_validate_order_before_http()

### Community 49 - "test_dashboard_exposes_missed_entries_in_payload_and_html"
Cohesion: 0.22
Nodes (3): App, main(), test_dashboard_exposes_missed_entries_in_payload_and_html()

### Community 50 - "cup-bot — lean Fyers ATH cup-breakout bot"
Cohesion: 0.22
Nodes (8): cup-bot — lean Fyers ATH cup-breakout bot, Daily run, Docker, Files, Modes (in `.env`), Security, Setup, Strategy

### Community 51 - "is_t2t_symbol"
Cohesion: 0.29
Nodes (5): is_t2t_symbol(), plain(), check_t2t_series(), test_rule6_t2t_series_fail(), test_rule6_t2t_series_pass()

### Community 52 - "SPEC — Round 3: Close remaining live-risk findings"
Cohesion: 0.29
Nodes (6): Constraints (unchanged), Deliverables in final reply, R3-1 (CRITICAL, NEW-1): `_reconcile_qty` MUST cancel/modify the old stop before re-placing — never stack sell-stops., R3-3 (from finding #4): `_cancel_tolerant` must NOT silently swallow a failed cancel during gone-cleanup., R3-4 (from finding #7): treat `None` as FAILURE for LIVE mutators (cancel/market_sell/modify_stop)., SPEC — Round 3: Close remaining live-risk findings

### Community 53 - "test_live_reconciliation.py"
Cohesion: 0.52
Nodes (5): _bot(), _state(), test_live_reconcile_does_not_duplicate_sell_stop(), test_live_reconcile_gone_position_cleans_up_no_phantom_sell_stop(), test_live_reconcile_new_position_creates_pos_state_and_sell_stop()

### Community 55 - "_mutator_ok"
Cohesion: 0.47
Nodes (5): _cancel_ok(), _mutator_ok(), 4. Catch-and-alert instead of raise-and-abort, 3.7 A modify/sell/cancel failure used to fail *silently*, test_mutator_ok_and_cancel_ok_are_mode_aware()

### Community 56 - "check_price_band"
Cohesion: 0.40
Nodes (4): check_price_band(), compute_price_band(), test_rule4_price_band_fail(), test_rule4_price_band_pass()

### Community 57 - "check_validity"
Cohesion: 0.40
Nodes (4): check_validity(), will_stop_survive_overnight(), test_rule7_validity_fail(), test_rule7_validity_pass()

### Community 60 - "test_screener_liquidity_filter"
Cohesion: 0.50
Nodes (3): test_screener_liquidity_filter(), history(), _make_df()

## Knowledge Gaps
- **66 isolated node(s):** `name`, `version`, `type`, `dev`, `build` (+61 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 387 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CupBot` connect `CupBot` to `test_ledger_tracking.py`, `Tracker`, `bot.py`, `test_gap_handling.py`, `auth_ui.py`, `test_round3_live_risk.py`, `._exit_pass`, `test_round2_live_risk.py`, `run.py`, `test_live_reconciliation.py`, `LiveOrderError`, `align_tick`, `test_live_entry_guard.py`, `test_live_fixes.py`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Why does `align_tick()` connect `align_tick` to `CupBot`, `PaperBroker`, `scanner.py`, `bot.py`, `LiveBroker`, `test_exchange_constraints.py`, `._exit_pass`, `fyers_client.py`, `exchange_constraints.py`, `check_price_band`, `watchlist_sync.py`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Why does `LiveBroker` connect `LiveBroker` to `PaperBroker`, `scanner.py`, `._exit_pass`, `fyers_client.py`, `FakeFyersClient`, `cup-bot — lean Fyers ATH cup-breakout bot`, `run.py`, `FakeFyers`, `_mutator_ok`, `align_tick`, `test_live_fixes.py`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `CupBot` (e.g. with `Tracker` and `2. Where everything is (file map)`) actually correct?**
  _`CupBot` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `Ledger` (e.g. with `App` and `Tracker`) actually correct?**
  _`Ledger` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `PaperBroker` (e.g. with `2. Where everything is (file map)` and `Files`) actually correct?**
  _`PaperBroker` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `LiveBroker` (e.g. with `1. Where this came from: two independent fix efforts, merged` and `4. Catch-and-alert instead of raise-and-abort`) actually correct?**
  _`LiveBroker` has 5 INFERRED edges - model-reasoned connections that need verification._