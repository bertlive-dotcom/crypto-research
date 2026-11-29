# Staging v2 — migration audit

**Scope:** read-only audit of `main` at `c8d478cd65ce8551848fb19fd36ef958f984dfd1` before rebuilding the Supabase staging project.

**Branch:** `recovery/staging-v2-prep`

**Safety boundary:** this audit does not apply SQL, change Supabase projects, pause/delete the existing staging project, deploy workers, or modify `main`.

## Repository findings

The canonical migration directory `supabase/migrations/` currently contains only `README.md`. There are no timestamped, ordered migration files to replay.

The SQL currently lives in three legacy/manual scripts:

| File | Purpose | Recovery assessment |
|---|---|---|
| `supabase/schema.sql` | Dashboard paper-trading state, events and save RPC | Candidate for first migration after local validation |
| `supabase/market_scanner_v1.sql` | Scanner paper state, runs, candidates, signals, lock and worker RPCs | Candidate for separate migration after contract validation |
| `supabase/pmi_v2.sql` | PMI snapshots, parser function, extensions and cron schedules | Do not replay as-is; split and review separately |

## Findings requiring action

### 1. No authoritative migration history

The repository README records that the migration registry was empty at the time of its earlier audit. The current staging database is not a reliable source of schema truth while it is in recovery mode. Therefore the legacy scripts cannot be assumed to match either the existing staging database or production.

### 2. Technical-alert table is used by application code but absent from the SQL baseline

`supabase_store.py` reads and writes `public.market_alert_events`. The table is not defined in `schema.sql`, `market_scanner_v1.sql` or `pmi_v2.sql`.

The application contract currently uses:
- `dedupe_key` (unique conflict key)
- `event_type`, `asset`, `label`, `detail`
- `daily_close`, `four_hour_close`
- `created_at`

A dedicated table migration is required before enabling technical-alert persistence. The UI-only `alert_class` field is intentionally not persisted by the current store.

### 3. PMI script is unsafe to replay directly

`supabase/pmi_v2.sql`:
- creates `pg_cron` and `pg_net` extensions;
- executes `DROP TABLE IF EXISTS pmi_private.ingestion_cursor`;
- creates a private processing function and schedules recurring HTTP fetch/processing jobs;
- reads `net._http_response` and installs three cron jobs at 15-minute intervals.

This combines schema, extension, and recurring-job side effects in one script. It must be split into schema-only and separately approved scheduler work. The ingestion cursor drop must not be carried into a fresh recovery migration.

### 4. Retention and storage controls

The scanner RPC deletes `scanner_runs` and `market_candidates` older than 30 days. The paper-trading events and PMI snapshots have no corresponding retention policy in the inspected scripts. Add bounded retention only after the product's required history window is agreed and query patterns are checked. Do not retain full provider `raw_data` indefinitely on the Free plan.

### 5. Security posture

The inspected legacy scripts enable RLS and revoke direct access from `anon` and `authenticated` on their tables. Their RPCs use `SECURITY DEFINER` with a fixed `search_path` and explicit grants to `service_role`. The new migration set must preserve least privilege, review every function's execution grants, and run Supabase security/performance advisors after deployment.

## Proposed migration order (not yet executable)

1. `core_paper_ledger`: `paper_trading_state`, `paper_trading_events`, save RPC.
2. `market_scanner_core`: scanner state/runs/candidates/signals/lock and three RPCs.
3. `technical_alerts`: missing `market_alert_events` table and unique `dedupe_key`.
4. `pmi_snapshot_schema`: snapshot table, constraints, indexes and RLS only; no extensions, cron jobs, HTTP jobs, or destructive statements.
5. PMI collector/scheduler: separate optional phase, only after confirming Free-plan extension availability, request volume, and retention budget.

The migration files must be created with the Supabase CLI migration generator, then validated against a disposable local PostgreSQL/Supabase instance before any remote action. No staging or production SQL should be run as part of this preparation branch.

## CLI compatibility note

Supabase CLI v3 is now the default. Database commands target the local stack unless `--remote` is explicitly supplied; hosted mutations require confirmation (or `--yes` in automation). New CLI projects may use `supabase/config.jsonc`; existing `config.toml` remains supported. All future remote commands must name the intended project explicitly and be reviewed before execution.

## Validation still required

- Reconcile the live production schema and migration registry when production access is healthy; never infer production schema from the failed staging database.
- Generate migrations using the CLI and run them locally from an empty database.
- Verify application table/column/RPC contracts against `supabase_store.py` and `scanner/store.py`.
- Test RLS and grants for `anon`, `authenticated`, and `service_role`.
- Verify retention and database-size budget before enabling collectors.
- Only after these checks: pause the old staging project if required to free a Free-plan project slot, then create and validate staging-v2.
