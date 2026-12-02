# AI CORE — Claude Trading Skills Crypto Pilot

**Status:** Architecture proposal / Phase 0  
**Date:** 2026-12-02  
**Target repository:** `bertlive-dotcom/crypto-research`  
**Base:** `main` at `c8d478cd65ce8551848fb19fd36ef958f984dfd1`  
**Working branch:** `feature/ai-core-claude-trading-skills-crypto-pilot`  
**Operating mode:** shadow-first; paper-only after explicit validation  
**Out of scope:** live trading, exchange order APIs, wallet signing, private keys, deposits/withdrawals and production deployment.

## 1. Executive decision

Adapt selected ideas from `tradermonty/claude-trading-skills` as native, deterministic Python modules inside Crypto Research. Do not copy the upstream repository wholesale and do not make it the AI CORE orchestrator.

The upstream project contributes useful patterns for:
- risk-based position sizing;
- account-level drawdown circuit breakers;
- pre-trade discipline checks;
- persistent investment-thesis lifecycle and postmortems;
- strategy/backtest validation;
- descriptive crypto market-regime analysis.

The target repository already has substantial foundations:
- `trading_desk.py`: deterministic paper-entry/exit, sizing, fees and slippage;
- `scanner/`: Binance Spot scanner, six auditable deterministic stages and a separate scanner paper portfolio;
- `global_markets/crypto_feed.py` and `market_analysis.py`: read-only Binance OHLCV, closed-candle validation, RSI/MACD/trend/volatility and multi-timeframe structure;
- `assistant/service.py`: read-only composition service;
- Supabase paper ledger and scanner-specific persistence.

**Therefore, the pilot must extend these foundations, not create a competing trading engine, a second source of market data, or a duplicate paper ledger.**

## 2. Scope and non-goals

### Included
- Crypto Spot research and paper-trading workflow.
- Existing canonical crypto watchlist: BTC, ETH, SOL, LINK, XLM, SUI, HYPE, XMR, LEO, BAT, PEPE, BEAM and ANVL.
- Explicit Binance pair/listing checks; unavailable pairs remain unavailable and are never silently substituted.
- 4h and 1d regime context from closed candles; 1h scanner candidates where available.
- Long-only Spot in the first pilot, matching current scanner capabilities.
- Shadow decisions first, then paper-only integration after test gates.
- Auditable decisions, persistent thesis history and deterministic validation.

### Excluded
- Real exchange execution, authenticated exchange clients, order placement/cancellation and live trading switches.
- Wallet signing, seed phrases, private keys or on-chain wallet automation.
- Short positions, margin, leverage, derivatives and futures.
- Solana token discovery or holder analytics not already supported by verified feeds.
- Changes to production Render/Streamlit deployments, Supabase production schema or existing worker schedules during Phase 0.
- Claims of predictive accuracy or profitability based only on unit tests or in-sample backtests.

## 3. Target architecture

```text
AI CORE Orchestrator (external agent coordination)
        |
        | typed requests / validated artifacts
        v
Crypto Research — AI CORE Trading Intelligence
  1. Market Context Adapter
  2. Candidate Normalizer
  3. Regime & Signal Review
  4. Position Sizer
  5. Risk Engine / Circuit Breaker
  6. Thesis & Trade Memory
  7. Strategy Validation
  8. Paper Execution Adapter (existing engine only)
        |
        +--> global_markets / Binance public Spot data (read-only)
        +--> scanner / existing candidate and six-stage pipeline
        +--> trading_desk.py / existing paper execution and accounting
        +--> Supabase / existing scanner and paper stores; additive migrations only if needed
        +--> read-only assistant API / dashboard reporting
```

The four AI CORE agent roles remain orchestration roles, not duplicated trading engines:

| AI CORE role | Responsibility | Allowed actions |
|---|---|---|
| Research | Read market snapshots, regime and candidate evidence; produce a sourced thesis draft | Read-only |
| Planner | Produce entry/stop/target scenarios and proposed size using deterministic tools | Calculate only; cannot execute |
| Writer | Format thesis, decision rationale, reports and postmortems | Write reports / journal through validated service |
| Reviewer | Independently check data quality, policy, risk and strategy evidence | Approve, reject or request review; cannot execute |

The existing six scanner stages remain deterministic software stages. They are not represented as autonomous LLM agents and are not replaced by the four AI CORE roles.

## 4. Module design and upstream adaptation map

| Native module (proposed) | Upstream pattern | Existing foundation to reuse | Pilot behaviour |
|---|---|---|---|
| `market_regime` | crypto-regime-analyzer / market-regime-daily | `global_markets.market_analysis` | Classify 1d + 4h structure; report risk context, not an allocation command |
| `position_sizing` | position-sizer | `trading_desk.size_position` | Risk-budget sizing with explicit stop distance, portfolio exposure and caps |
| `risk_engine` | drawdown-circuit-breaker / exposure-coach | `scanner.market_scanner.apply_paper_rules`, paper ledger | Daily/weekly/monthly realized-loss, losing streak, exposure and data-integrity gates |
| `pre_trade_gate` | pre-trade-discipline-gate | `scanner.agents`, existing hard checks | Require candidate, source, closed-candle timestamp, thesis, stop and valid size |
| `thesis_store` | trader-memory-core | Existing Supabase stores and event patterns | IDEA → REVIEWED → PAPER_ACTIVE → PAPER_CLOSED / INVALIDATED, immutable event history |
| `strategy_validation` | backtest-expert | Existing tests and historical candle adapters | Deterministic replay, fees/slippage, walk-forward and holdout checks |
| `paper_adapter` | workflow execution hand-off | `trading_desk.paper_entry`, `update_position_from_candle` | Solely invoke existing paper engine after all gates pass |

No upstream Python script should be copied before its license, dependencies, input/output contract and test coverage are reviewed. Reimplement the required logic against the repository's existing types and conventions.

## 5. Contracts and data flow

All modules exchange versioned, JSON-serializable records. Use UTC ISO-8601 timestamps, canonical symbols and explicit provenance. Numeric trading values must be finite; reject booleans, NaN, infinity, non-positive prices and malformed quantities. Use `Decimal` or a documented decimal-safe boundary for monetary/risk calculations; convert to the existing engine's numeric types only at its adapter boundary.

### Core records

- `MarketSnapshot`: canonical symbol, provider symbol, venue/market type, quote currency, interval, closed-candle timestamp, observed timestamp, OHLCV, source and freshness result.
- `Candidate`: stable candidate ID, symbol, direction (LONG only in v1), source signal ID, strategy ID/version, evidence references, regime context and data-quality status.
- `TradePlan`: entry reference, invalidation/stop, target(s), stop distance, reward/risk, expiry, rationale and assumptions.
- `SizingDecision`: equity basis, risk fraction, risk budget, stop distance, raw and capped notional, final quantity, exposure before/after and binding constraint.
- `RiskDecision`: ALLOW / BLOCK / REVIEW, triggered rules, metrics, data-quality status, as-of timestamp and policy version.
- `ThesisRecord`: stable thesis ID, lifecycle status, original hypothesis, evidence, plan, sizing, linked paper position and append-only status history.
- `PaperExecutionResult`: existing engine position/trade IDs, simulated fills, fees, slippage, stop/target and realized/unrealized P&L.

### Required flow

1. Read only validated closed candles from existing market feeds.
2. Normalize candidate identity and attach provider/source timestamps.
3. Reject stale, incomplete, mixed-symbol, forming-candle or unsupported-market data.
4. Calculate descriptive market regime and candidate evidence.
5. Produce a thesis and trade plan; no agent may invent missing price/volume/on-chain inputs.
6. Calculate position size from equity, stop distance and exposure constraints.
7. Run the independent risk engine and pre-trade discipline gate.
8. In Phase 1, persist the decision as **shadow-only**; do not call paper entry.
9. In Phase 2, only an explicit paper-mode adapter may call the existing `paper_entry` path.
10. Persist all accepted, rejected and blocked outcomes with reasons; reconcile exits through the existing paper exit engine.

## 6. Initial crypto risk policy

The values below are proposed pilot defaults, not copied blindly from an equity framework. They must be config-driven, visible in every report and tested at boundaries.

| Control | Pilot default | Behaviour |
|---|---:|---|
| Risk per trade | 1.0% of virtual equity | Hard maximum 2.0%; no Kelly auto-allocation |
| Maximum single position | 10% of virtual equity | Lower of this and risk-budget notional |
| Aggregate open exposure | 25% of virtual equity | Block if exceeded |
| Daily realized loss | 2.0% of start-of-day equity | Halt new paper entries until next UTC day |
| Weekly realized loss | 5.0% of start-of-week equity | Halt new entries until next UTC week |
| Monthly realized loss | 8.0% of start-of-month equity | Halt new entries until next UTC month |
| Consecutive losing closes | 2 | 24-hour cooldown |
| Missing / conflicting risk ledger | Any | Fail closed: BLOCK |
| Stale or incomplete market inputs | Any decision-critical field | BLOCK or REVIEW; never infer |

Additional rules:
- The strictest limit across the new risk engine and existing scanner/desk rules wins.
- Do not silently change the existing $80 scanner portfolio, its max-three-position control, its $2.40 daily loss limit, or the existing 3%/6% scanner SL/TP defaults in this pilot.
- The existing Trading Desk defaults (1% risk, 10% position cap, 25% aggregate exposure, fees/slippage) remain authoritative for its own portfolio until a separately reviewed migration.
- Keep the scanner portfolio and dashboard paper portfolio separate; no shared singleton or concurrent writes.
- Circuit-breaker thresholds use explicit UTC boundaries in the crypto pilot, not the upstream project's New York equity-session calendar.
- Unrealized P&L is reported separately and must not be mixed into realized daily loss calculations unless a separately versioned policy explicitly says so.
- A risk decision is advisory software control; it is not broker-side enforcement.

## 7. Persistence strategy

Phase 0 and Phase 1 must not mutate the live Supabase schema.

First audit the current `supabase/schema.sql`, `supabase/market_scanner_v1.sql`, existing migration history, RLS grants, RPCs and the current data consumers. Reuse:
- `scanner_runs`, `market_candidates`, `trading_signals`, `scanner_paper_state` for scanner-owned records;
- `paper_trading_state` and `paper_trading_events` for the existing dashboard paper ledger.

Do not write scanner state into the dashboard singleton or vice versa.

If the audit proves additional durable thesis/risk records are needed, propose a separate additive migration (do not execute it in Phase 0). Expected entities:
- `ai_core_theses`: current thesis snapshot and lifecycle status;
- `ai_core_thesis_events`: append-only transitions and postmortem events;
- `ai_core_risk_decisions`: versioned risk decisions, triggered rules and source ledger watermark;
- optional `ai_core_strategy_runs`: reproducible backtest/walk-forward metadata and dataset manifest.

Every new table requires primary keys, unique idempotency keys, UTC timestamps, indexes, RLS enabled, explicit least-privilege grants and service-role-only writes. Never put service-role credentials in code, browser clients, commits or test fixtures. Migration must be reviewed and backed up before any external application.

## 8. Mode and execution safety

Implement explicit configuration with the following semantics:

- `shadow` (default): compute and persist proposed decisions; no portfolio mutation and no paper entries.
- `paper`: may call only the existing simulated `paper_entry` and paper-exit functions after every gate passes.
- Any unknown value, missing mode or value other than the exact supported modes: fail closed.
- There is deliberately **no `live` mode** and no live-execution adapter in this feature.

Safety invariants:
1. No exchange order endpoints or authenticated exchange client imported by this package.
2. No wallet, signing, key-management or withdrawal functionality.
3. No new execution code path; reuse existing paper engine only.
4. Shadow mode must be incapable of mutating any portfolio state.
5. Reviewer cannot override hard risk/data gates.
6. Every decision is traceable to source data, code/config version and strategy version.
7. Duplicate candidate processing is idempotent.
8. CI tests must assert that non-paper modes never invoke `paper_entry`.
9. No deployment workflow, Render Blueprint, Streamlit secrets or production Supabase changes in the pilot branch.

## 9. Implementation plan

### Phase 0 — Architecture and baseline (this branch's first deliverable)
- Record current main SHA and confirm no production files changed.
- Document upstream-to-native mapping and data contracts.
- Audit existing paper engines, scanner controls, Supabase schema and test suites.
- Identify existing duplicate features and reuse them rather than reimplementing.
- Deliver: this design document and a file-level implementation checklist.

### Phase 1 — Shadow-only foundations
- Add typed records and schema validation for candidate, plan, sizing and risk decisions.
- Add a crypto regime adapter around existing closed-candle analysis.
- Add deterministic sizing adapter that compares proposed size with existing engine limits.
- Add circuit breaker with UTC windows, realized P&L only, losing-streak cooldown and fail-closed ledger validation.
- Add pre-trade gate and append-only in-memory/test journal; no production DB writes.
- Deliver: unit tests, fixtures and deterministic shadow reports.

### Phase 2 — Paper integration (still no live execution)
- Add an explicit paper adapter that wraps existing `paper_entry` and exit functions.
- Keep scanner and dashboard paper portfolios isolated.
- Add idempotency keys and restart-safe lifecycle reconciliation.
- Add additive Supabase migration only after schema/RLS audit and separate approval.
- Deliver: paper-only integration tests and a staging-only test plan.

### Phase 3 — Strategy validation
- Reproducible candle datasets with source URL/provider, retrieval time, symbol map, hashes and delisting policy.
- No-lookahead rules: closed candles only; point-in-time symbol universe; no survivorship shortcuts.
- Chronological train/validation/holdout or walk-forward partitions.
- Fees, slippage, spread and conservative fill assumptions.
- Report trade count, expectancy, profit factor, max drawdown, exposure, win rate, MAE/MFE and confidence/uncertainty.
- Reject strategy promotion if holdout is absent, data manifest is incomplete or sample is too small.
- Deliver: reproducible validation report. No claim of profitability.

### Phase 4 — AI CORE agent integration
- Expose only typed, permission-scoped tools to Research, Planner, Writer and Reviewer.
- Research reads market snapshots and creates evidence-backed thesis drafts.
- Planner requests sizing and risk calculations; it cannot bypass them.
- Writer writes reports and approved thesis events.
- Reviewer checks provenance, data quality, policy version and strategy evidence.
- Orchestrator coordinates but cannot change a BLOCK decision.
- Deliver: agent contract tests and read-only integration first.

## 10. File-level implementation checklist

Proposed new package (subject to baseline audit):

```text
ai_core_trading/
  __init__.py
  models.py                 # typed, versioned domain contracts
  config.py                 # validated shadow/paper policy
  market_regime.py          # adapter to global_markets
  candidate.py              # candidate normalization and provenance
  position_sizing.py        # deterministic risk sizing
  risk_engine.py            # drawdown and exposure controls
  pre_trade_gate.py         # mandatory checklist and gate
  thesis_store.py           # lifecycle and event model
  strategy_validation.py   # reproducible replay / walk-forward contract
  paper_adapter.py          # wrapper around existing paper engine only
  service.py                # orchestration facade; no LLM dependency
tests/
  test_ai_core_trading_models.py
  test_ai_core_trading_sizing.py
  test_ai_core_trading_risk.py
  test_ai_core_trading_gate.py
  test_ai_core_trading_shadow.py
  test_ai_core_trading_paper_adapter.py
docs/
  AI_CORE_CLAUDE_TRADING_SKILLS_CRYPTO_PILOT.md
```

Avoid creating duplicate implementations if an existing module already satisfies the contract. The final package layout must follow the actual dependency graph found during Phase 0.

## 11. Acceptance criteria

Phase 1 is complete only when:
- All candidate and market data contracts reject malformed, stale, future, forming-candle and unsupported data.
- Risk sizing tests prove risk budget and exposure caps are never exceeded.
- Circuit-breaker tests cover UTC day/week/month boundaries, two-loss cooldown, empty history, duplicate thesis IDs, malformed ledgers and partial state.
- The strictest applicable existing/new risk control always wins.
- Every allow/block/review outcome includes deterministic reasons and policy version.
- Shadow mode produces no portfolio mutation, no paper entry and no external side effect.
- No live order/wallet/authenticated exchange code path is added.
- Existing scanner, trading desk, assistant and global-market test suites remain green.
- Main remains unchanged; no deployment or production migration is performed.

Phase 2 additionally requires restart/replay/idempotency tests and an approved additive migration plan before any staging database is touched.

## 12. Rollback and change control

- Work only on `feature/ai-core-claude-trading-skills-crypto-pilot`.
- Do not merge, rebase or cherry-pick into `main` as part of this pilot.
- Do not alter existing branches or production workers.
- Keep the initial implementation shadow-only.
- Any schema change must be additive, separately reviewed and accompanied by a rollback/backup procedure.
- Any future live-trading discussion requires a separate explicit decision, threat model, security review and new architecture; it is not a continuation of this pilot.

## 13. Reference material

- Upstream framework: https://github.com/tradermonty/claude-trading-skills
- Existing Crypto Research: https://github.com/bertlive-dotcom/crypto-research
- GitHub REST Git database workflow: https://docs.github.com/en/rest/guides/using-the-rest-api-to-interact-with-your-git-database
- Existing repository contracts: `AI_TRADING_DESK.md`, `MARKET_SCANNER_V1.md`, `GLOBAL_MARKET_ENGINE.md`, `AI_TRADING_ASSISTANT_PROVIDER_AUDIT.md`, `trading_desk.py`, `scanner/`, `global_markets/`, `assistant/` and `supabase/`.
