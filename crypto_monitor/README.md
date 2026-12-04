# AI CORE Crypto Market Monitor v1.0 — Sprint 1

## Approved configuration
- Universe: BTCUSD, ETHUSD, SOLUSD, LINKUSD, XLMUSD, SUIUSD, HYPEUSD.
- Runner cadence: one cycle per UTC hour; duplicate runs within the same hour are suppressed.
- Ingestion: Binance Spot public OHLCV for 1h, 4h and 1d; maximum 200 candles per pair/interval.
- Analytics: existing shared analyzer receives closed 4h and 1d candles only. The 1h stream is used for ingestion coverage and gap checks, not technical scoring.
- Alert policy: important only.
- Runtime mode: simulation / read-only market data. Order execution is prohibited.
- Persistence: disabled. No Supabase connection or migration is included.

## Sprint 1 components
- `HourlyMonitorRunner`: immediate run plus UTC-hour aligned loop; one run per hour, with explicit force option for manual validation.
- `inspect_feed_quality`: maps provider symbols (for example BTCUSDT) back to canonical assets (BTCUSD), counts only closed candles, and reports freshness, duplicates, estimated missing candles and pair coverage.
- `CryptoMonitorService`: requests all three ingestion intervals, checks their quality, and passes only 4h/1d into the existing shared analytics module. This avoids changing shared production scanner semantics.

## Quality semantics
A symbol/interval pair is current only when it has at least one fully closed candle, no malformed or duplicate candles, no detected time gaps, and its latest close is within the interval-specific freshness threshold. Missing data remains missing; it is never replaced with zero. Coverage is measured over the 21 requested symbol/interval pairs.

## Safety boundaries
No writes, scheduler deployment, notifications, Supabase access, paper-trade ledger, exchange account access or live orders are enabled. The runner is a local process utility only; starting it in production is not part of this sprint.

## Tests
Run from repository root:
```bash
python -m unittest tests.test_crypto_monitor tests.test_crypto_monitor_sprint1 -v
```
Tests use fake feeds, clocks and services; they do not call Binance, Supabase or trading endpoints.

## Next validation gates
1. Execute both test modules in a clean Python environment.
2. Run one manual read-only market-data cycle and inspect all 21 quality records.
3. Validate candle-gap behavior across an exchange/API interruption.
4. Only then consider Sprint 2 scoring/indicator expansion. Database persistence and deployment require separate review and explicit approval.
