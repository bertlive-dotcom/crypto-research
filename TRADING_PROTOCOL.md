# Trading Protocol — AI CORE v1

## 1. Purpose
This protocol governs how a trading hypothesis becomes a reproducible strategy and how that strategy may progress through research, validation, and paper trading. It is the operating rulebook; it does not itself create trading signals.

## 2. Operating constraints
- Initial scope: crypto research and simulation.
- Execution mode: paper/simulation only.
- No live exchange orders, wallet signing, custody, or private exchange credentials.
- Market Scanner v1 uses Binance Spot data and currently authorizes LONG paper entries only.
- Shared functions in `trading_desk.py` may support simulated SHORT positions; this does not authorize SHORT entries in the Spot scanner.
- Scanner and dashboard paper portfolios remain separate.
- Human review is required before any strategy promotion to paper trading.

## 3. Required strategy record
Every strategy must have a unique ID, owner, version, status, hypothesis, intended market/universe, timeframe, data sources, signal rules, entry/exit rules, invalidation conditions, position-sizing method, cost model, validation plan, and audit history. The canonical template is `STRATEGY_SPEC.yaml`.

## 4. Decision rules
1. Research must state what market behavior is expected and why it may persist.
2. The hypothesis must be falsifiable and include conditions that would disprove it.
3. Strategy rules must be deterministic and implementable without subjective interpretation.
4. The implementation must be traceable to a versioned specification.
5. Validation data must not be used to tune parameters after the final holdout is opened.
6. Missing or stale required inputs fail closed.
7. Costs and execution assumptions must be explicit; unknown costs are not zero.
8. Failed gates block progression. Exceptions require a documented human decision and cannot override safety/security hard stops.

## 5. Prohibited practices
- Look-ahead or future-candle information.
- Repainting indicators or using an unfinished candle without an explicit intrabar model.
- Silent imputation of missing prices, timestamps, volume, fees, or slippage.
- Selecting a strategy solely because it has the best historical return.
- Repeatedly tuning against the final holdout.
- Omitting rejected signals, failed runs, or material incidents from the audit trail.
- Using a paper-trading result as proof of live profitability.
- Enabling live execution through an agent or configuration change under this protocol.

## 6. Required audit trail
Record strategy ID/version, specification hash, code commit, dataset/source version, run ID, parameters, UTC timestamps, validation split boundaries, costs, rejected observations, metrics, gate decision, reviewer, and decision rationale.

## 7. Review and change control
Changes to entry/exit rules, universe, timeframe, data source, cost assumptions, or risk limits create a new strategy version and require impact assessment. Preserve prior specifications and validation results. A new version does not inherit approval automatically.

## 8. Promotion authority
Agents may prepare evidence and recommend a decision. Only the designated human reviewer may approve promotion to paper trading. This protocol grants no authority to deploy or trade real capital.
