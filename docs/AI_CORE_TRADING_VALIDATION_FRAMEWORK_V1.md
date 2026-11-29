# AI CORE — Trading Strategy Validation Framework v1

## Status
Sprint 0 — architecture and governance specification. Documentation only; no runtime behavior, database schema, deployment, or live execution changes.

## Purpose
Establish one auditable lifecycle for proposing, specifying, implementing, validating, simulating, and governing trading strategies in crypto-research. The framework adapts the ten-stage roadmap in *Hoja de Ruta del Trader* and reuses the repository's existing Market Scanner, deterministic paper-trading engine, risk controls, tests, and CORE-041 read-only validation feed.

## Repository baseline and reuse decisions
- `trading_desk.py` remains the authoritative deterministic simulation primitive for signal eligibility, sizing, fees, slippage, entries, exits, and P&L.
- `scanner/` remains the Market Scanner and deterministic paper pipeline. Its current Spot scanner is LONG-only; SHORT support in shared simulation primitives does not imply SHORT scanner execution.
- `assistant/strategy_validation_feed.py` and CORE-041 are read-only inputs for closed scanner paper trades and candidates. They are not a backtest engine and do not establish statistical robustness.
- `tests/` remains the test location and existing unittest conventions are retained.
- Existing Supabase schemas and tables are not changed in Sprint 0. Do not infer a verified migration baseline from legacy SQL scripts.
- The scanner portfolio and dashboard paper portfolio remain separate ledgers.

## Lifecycle and gates

| Stage | Required output | Gate to proceed |
|---|---|---|
| 1. Personal fit and objectives | Operator constraints, markets, horizon, time budget, risk tolerance | Objectives and constraints recorded |
| 2. Data and operating environment | Data sources, timestamps, quality rules, execution assumptions | Required data fields and freshness rules defined |
| 3. Trading protocol | Written philosophy, permissions, risk and operating rules | Protocol reviewed and versioned |
| 4. Research and hypothesis | Falsifiable market hypothesis and invalidation conditions | Hypothesis is testable and evidence plan exists |
| 5. Complete strategy specification | Machine-readable rules and universe | No ambiguous entry, exit, sizing, or filter rule |
| 6. Verifiable implementation | Deterministic implementation and tests | Code behavior matches specification |
| 7. Preliminary evaluation | Sanity checks and diagnostic report | Data, costs, timestamps, and bias checks pass |
| 8. Robustness and validation | In-sample/out-of-sample, walk-forward where applicable, sensitivity analysis | Pre-registered acceptance criteria pass |
| 9. Money management and portfolio | Position sizing, aggregate exposure, drawdown and correlation controls | Risk policy approves the strategy |
| 10. Production and continuous governance | Paper-trading evidence, monitoring, incident and rollback plan | Explicit human approval for each promotion |

A failed gate blocks promotion. A strategy may be returned to an earlier stage or rejected. Passing a gate is not evidence of future profitability.

## Four-agent responsibility model
The pilot uses four distinct review responsibilities. Initially these may be implemented as deterministic services/workflows; do not describe them as autonomous LLM agents unless separately implemented and tested.

1. **Research Agent** — gathers evidence, records the hypothesis, expected mechanism, alternative explanations, and invalidation conditions. It cannot approve its own hypothesis.
2. **Strategy Agent** — converts an approved hypothesis into a complete, unambiguous `STRATEGY_SPEC.yaml`, including universe, timeframe, signals, exits, costs, and acceptance criteria.
3. **Engineering Agent** — implements only the approved specification, supplies deterministic tests, and records code/data versions.
4. **Audit & Risk Agent** — independently checks data integrity, look-ahead/data leakage, cost assumptions, validation design, risk limits, and promotion evidence. It cannot waive failed hard gates.

Human approval remains mandatory for stage promotion to paper trading and for any future production discussion. No agent may unilaterally approve its own work.

## Validation principles
- Use only closed candles for decisions unless a strategy explicitly models intrabar execution and documents the required data.
- Preserve event time, observation time, source, symbol, timeframe, and data version.
- Prevent look-ahead bias, survivorship bias, data leakage, duplicate samples, and accidental use of future information.
- Model fees, spread, slippage, funding/borrow where applicable, and liquidity constraints. Missing costs remain unknown and block eligibility; never silently replace them with zero.
- Freeze the hypothesis, parameter search space, metrics, and pass/fail thresholds before inspecting the final holdout.
- Separate development/in-sample data from out-of-sample and final holdout data. Use walk-forward validation when the strategy and available history justify it.
- Report trade count, net expectancy, profit factor, win rate, maximum drawdown, exposure, turnover, costs, and performance by market regime. Metrics are descriptive; no single metric proves robustness.
- Treat parameter optimization as a diagnostic, not as a search for the best historical result.
- Record rejected signals and failed tests as well as successful trades.

## Promotion states
`IDEA → HYPOTHESIS_REVIEW → SPECIFIED → IMPLEMENTED → PRELIMINARY_CHECKS → ROBUSTNESS_REVIEW → RISK_APPROVED → PAPER_TRADING → HUMAN_PRODUCTION_REVIEW`

Any failed hard gate transitions to `BLOCKED` or `REWORK_REQUIRED`. Production is not enabled by this framework and requires a separate explicit decision, security review, and implementation scope.

## Sprint 0 non-goals
- No live exchange orders, wallet signing, or private exchange credentials.
- No changes to Render, Supabase, staging, secrets, or deployment configuration.
- No new database migration.
- No automatic strategy promotion or agent-controlled risk override.
- No claim that the current scanner has a statistically validated edge.

## Sprint 0 acceptance criteria
- Existing components and their boundaries are documented.
- The strategy lifecycle, agent responsibilities, promotion gates, and no-live-trading boundary are explicit.
- A machine-readable strategy specification template exists.
- Trading protocol, validation checklist, and risk policy are versioned.
- The documents distinguish existing repository behavior from proposed future capabilities.
