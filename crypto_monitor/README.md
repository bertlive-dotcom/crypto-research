# AI CORE Crypto Market Monitor v1.0 — Sprint 0

## Approved configuration
- Universe: BTCUSD, ETHUSD, SOLUSD, LINKUSD, XLMUSD, SUIUSD, HYPEUSD.
- Scheduler target: one cycle every 60 minutes (scheduler is not implemented in Sprint 0).
- Candle inputs: Binance Spot closed 4h and 1d candles, up to 200 bars per interval.
- Alert policy: important only. Sprint 0 allowlist: confirmed multi-timeframe trend and sustained relative-strength outperformance vs BTC.
- Runtime mode: simulation / read-only market data. Order execution is prohibited.
- Persistence: disabled in Sprint 0. No Supabase migration or connection is included.

## Reused repository components
- global_markets.crypto_feed.CryptoWatchlistFeed for Binance public Spot OHLCV.
- global_markets.market_analysis.analyze_feed for candle freshness and technical indicators.
- global_markets.alerts.build_technical_alerts for deterministic alert candidates.

No duplicate indicators or exchange adapter are introduced. The monitor wrapper is independently testable through an injected feed.

## Data contracts
The cycle contract is versioned (contract_version=1.0) and carries run ID, UTC timestamps, the exact seven-symbol universe, cycle status, per-interval freshness, analysis results, important alerts, and explicit simulation/order-safety flags. Alert IDs are deterministic dedupe keys derived from the underlying technical rule.

Statuses: ok (all seven assets have current data), partial (some assets current), rejected (none current), error (reserved for a future runner-level failure envelope).

Missing provider data is represented as unavailable/freshness metadata; it is never converted to zero or silently substituted. Technical scores are screening metrics, not investment recommendations.

## Sprint 0 boundaries
Included: immutable config, provider-neutral payload/alert contracts, service orchestration skeleton, and offline unit tests.

Not included: scheduler/daemon, notification delivery, database schema or writes, dashboard UI, paper-trade order/position ledger, backtesting, deployment, secrets, exchange account access, or live orders.

## Local test
Run from the repository root:

    python -m unittest tests.test_crypto_monitor -v

Tests use fake feeds and fixed timestamps; they do not call Binance, Supabase, or any trading endpoint.

## Next gates
1. Review Sprint 0 diff and approve contract/config semantics.
2. Sprint 1: implement hourly runner and candle-gap/coverage checks.
3. Sprint 2: add persisted monitor history only after a separately reviewed migration on disposable/local Supabase.
4. Later: add paper trading as a separate simulation module after the data and signal engine pass validation.

Production deployment and any remote Supabase operation require separate explicit approval.
