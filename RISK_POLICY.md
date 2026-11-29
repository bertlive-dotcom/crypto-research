# Risk Policy — AI CORE Crypto Research v1

## 1. Scope and safety boundary
This policy applies to research and paper-trading workflows in crypto-research. It does not authorize live trading, exchange order submission, wallet access, or custody. Any future live-execution proposal requires a separate explicit decision, security review, and risk approval.

## 2. Existing simulation controls (repository baseline)
The following are existing defaults documented in the repository; they are not universal strategy targets:
- `trading_desk.py`: default risk budget 1% of current virtual cash per trade.
- Shared paper engine: maximum position notional 10% of virtual cash and maximum aggregate open exposure 25%.
- Shared paper engine defaults: fee rate 0.10% and adverse slippage 0.30% per side.
- Market Scanner: separate USD 80 virtual portfolio, at most three open positions, daily realized-loss limit USD 2.40, and scanner-specific stop/target defaults of 3%/6%.
- AI Crypto Trading Desk documentation describes a separate set of defaults and filters. Do not merge these configurations or assume they apply identically to the Market Scanner.

The implementation and configuration in the target branch remain authoritative. Before any code change, reconcile this policy against the exact runtime path and tests.

## 3. Risk terminology
- **Risk per trade:** planned loss at the stop, expressed as a fraction of current equity.
- **Position notional:** market value of the position; it is not the same as risk per trade.
- **Aggregate exposure:** sum of open position notionals under the applicable portfolio rules.
- **Drawdown:** decline from a defined equity peak.
- **Daily loss:** realized and, where specified, unrealized loss over a defined UTC day.

A percentage risk budget cannot be applied as a position-notional percentage without accounting for stop distance.

## 4. Framework limits
- Use 1% of current virtual equity as the baseline per-trade risk assumption when compatible with the selected paper engine.
- Any proposed increase, including up to 2%, requires a strategy-specific risk review and explicit human approval; it is not a default.
- Never exceed the active engine's position, aggregate exposure, maximum-position-count, or daily-loss controls.
- No strategy may relax shared controls or bypass a hard gate.
- No cross-portfolio netting: scanner and dashboard paper ledgers remain independent unless a separately reviewed portfolio architecture is approved.
- Size positions using the actual stop distance, costs, available cash, and applicable exposure limits.
- If stop distance, equity, execution cost, or exposure cannot be computed reliably, do not open the simulated position.

## 5. Required portfolio metrics
Report at minimum: current virtual equity, cash, open notional, aggregate exposure, risk at stop, realized/unrealized P&L, maximum drawdown, daily loss, asset concentration, and correlated exposure. State the calculation window and quote currency.

## 6. Stop and kill-switch conditions
Pause new simulated entries when any of the following occurs:
- Required market data is missing, stale, malformed, or unsynchronized.
- Position state or ledger reconciliation fails.
- A risk limit is breached or cannot be evaluated.
- Repeated execution simulation errors or unexpected fees/slippage occur.
- Duplicate or contradictory signals indicate an integrity issue.
- Monitoring or persistence is unavailable where required for safe operation.

Preserve state and audit evidence, stop new entries, and require human review before resuming. Do not automatically delete or rewrite historical trades.

## 7. Strategy-specific risk approval
Before paper activation, record:
- virtual capital and quote currency;
- stop model and maximum loss per trade;
- maximum position notional and aggregate exposure;
- maximum simultaneous positions;
- daily/weekly loss limits;
- concentration/correlation controls;
- fees, spread, slippage, and funding assumptions;
- conditions that pause the strategy;
- reviewer, approval date, and specification version.

## 8. No live-trading permission
A strategy passing this policy is approved only for the specifically reviewed simulation scope. It is not approval for live execution or a recommendation to invest.
