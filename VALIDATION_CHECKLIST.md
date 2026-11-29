# Strategy Validation Checklist — AI CORE v1

Use one checklist per strategy version. Mark each item PASS, FAIL, or NOT_APPLICABLE and attach evidence. An unanswered required item is not a pass.

## A. Hypothesis and specification
- [ ] Hypothesis describes a specific market behavior and proposed source of edge.
- [ ] Hypothesis is falsifiable and has explicit invalidation conditions.
- [ ] Universe, venue, quote currency, timeframe, and session rules are explicit.
- [ ] Entry, exit, stop, target, filters, and position sizing are deterministic.
- [ ] Long/short permissions match the actual venue and implementation.
- [ ] Parameter search space and acceptance thresholds were recorded before final validation.

## B. Data quality
- [ ] Source, symbol, timeframe, event timestamp, observation timestamp, and timezone are recorded.
- [ ] Candles are closed, or an intrabar model is explicitly specified and tested.
- [ ] Duplicate, missing, out-of-order, stale, and malformed observations are detected.
- [ ] Price/volume units, quote currency, symbol mapping, and corporate/token events are handled.
- [ ] Data gaps are not silently treated as zero returns or contiguous bars.
- [ ] Dataset version and retrieval window are reproducible.

## C. Implementation correctness
- [ ] Implementation maps one-to-one to the approved strategy specification.
- [ ] Unit tests cover signal boundaries, missing inputs, timestamps, entries, exits, and sizing.
- [ ] No future data, look-ahead, leakage, or accidental use of unfinished candles.
- [ ] Deterministic replay produces the same decisions from the same inputs.
- [ ] Rejected signals and rejection reasons are recorded.
- [ ] Code commit and configuration are captured with each run.

## D. Execution realism and costs
- [ ] Fees are included on entry and exit.
- [ ] Spread and adverse slippage are modeled.
- [ ] Funding, borrow, or other venue costs are included where applicable.
- [ ] Liquidity, volume, and order-size constraints are considered.
- [ ] Missing or inconsistent cost inputs remain unknown and block approval.
- [ ] Gross P&L, costs, and net P&L reconcile within documented tolerances.

## E. Preliminary sanity checks
- [ ] Trade direction and P&L sign are correct for long and short.
- [ ] Stop-loss and take-profit behavior is tested, including gaps and candle boundaries.
- [ ] Position sizing and aggregate exposure limits are tested.
- [ ] Duplicate entries, repeated candles, and overlapping positions are controlled.
- [ ] Results are checked by time period, symbol, and market regime.
- [ ] No implausible return, fill, or cost result is left unexplained.

## F. Robustness
- [ ] Development/in-sample and out-of-sample periods are separated chronologically.
- [ ] Final holdout was not used for parameter selection.
- [ ] Walk-forward validation is used where applicable and split boundaries are documented.
- [ ] Sensitivity analysis checks nearby parameters rather than only the optimum.
- [ ] Results are not dependent on one asset, one trade, or a narrow time window.
- [ ] Performance is evaluated net of all modeled costs.
- [ ] Sample size and uncertainty are reported; insufficient evidence is labelled inconclusive.
- [ ] Acceptance thresholds were set before final holdout evaluation and are met.

## G. Portfolio and risk
- [ ] Per-trade risk and notional sizing are distinguished.
- [ ] Position, total exposure, concentration, correlation, and drawdown limits are explicit.
- [ ] Portfolio-level interactions with existing positions are tested.
- [ ] Daily/weekly loss limits and stop conditions are explicit.
- [ ] Risk assumptions match the actual paper engine and venue.

## H. Paper-trading readiness
- [ ] Audit & Risk review is independent of strategy implementation.
- [ ] Human approval is recorded before paper activation.
- [ ] Monitoring, incident response, pause, and recovery procedures exist.
- [ ] Paper ledger records timestamps, source, fees, slippage, and exit reasons.
- [ ] Forward-simulation duration and minimum evidence requirements are defined.
- [ ] Results are explicitly labelled simulation-only and not proof of live profitability.

## Decision
- Strategy ID/version:
- Review date (UTC):
- Evidence links / run IDs:
- Failed or incomplete gates:
- Decision: BLOCKED / REWORK_REQUIRED / APPROVED_FOR_PAPER_REVIEW
- Reviewer and rationale:
