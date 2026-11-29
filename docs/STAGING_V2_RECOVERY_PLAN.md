# crypto-research-staging-v2 — cost-zero recovery plan

## Target and constraints

- Supabase organization plan: Free.
- Monthly budget: USD 0.
- Target project name: `crypto-research-staging-v2`.
- Existing project `crypto-research-staging`: preserve; pause only if required to free a Free-plan project slot.
- Production project `crypto-research`: read-only throughout recovery.
- No deployment or worker activation until schema and application contracts pass validation.

## Phase A — repository preparation

1. Keep all work on `recovery/staging-v2-prep`.
2. Preserve the three legacy SQL files as historical references; do not overwrite them.
3. Generate timestamped migrations using the installed Supabase CLI (never hand-invent migration filenames).
4. Split schema creation from extensions, cron jobs, and external HTTP calls.
5. Add automated SQL contract checks for every table, column, RPC, grant, and RLS expectation used by the Python stores.

## Phase B — local validation at zero hosting cost

1. Use a local Supabase CLI stack / local PostgreSQL only.
2. Apply the migration chain to an empty local database.
3. Run schema and contract tests.
4. Run negative permission tests for `anon` and `authenticated`, and positive server-role tests.
5. Inspect database size and retention behavior with representative synthetic data.
6. Do not link the local CLI to a remote project during this phase.

## Phase C — free project slot

Only when Phase B is green:
1. Recheck the organization's project count and current project statuses.
2. Pause `crypto-research-staging` only if a third project cannot be created under Free while both current projects are active.
3. Do not delete the old project.
4. Create `crypto-research-staging-v2` only if Supabase quotes USD 0. If any non-zero recurring or one-off cost is returned, stop and ask before proceeding.

## Phase D — staging-v2 bootstrap

1. Wait until the new project reports `ACTIVE_HEALTHY`.
2. Verify region and project reference.
3. Apply only the locally validated schema migrations to staging-v2.
4. Run smoke tests, RLS/grant checks, and Supabase advisors.
5. Do not enable `pg_cron`, `pg_net`, scheduled collectors, or workers in the initial bootstrap.
6. Confirm database size, logs, and quota usage before connecting any application.

## Phase E — controlled reconnection

1. Configure staging-only secrets; never copy production secrets into staging by default.
2. Point one test instance of the dashboard to staging-v2.
3. Validate paper ledger reads/writes, scanner RPCs, and technical-alert persistence.
4. Enable scanner worker only after the data contract passes.
5. Treat PMI as a later opt-in phase with explicit storage retention and schedule limits.

## Stop conditions

Stop without remote changes if:
- local migration replay fails;
- production schema cannot be distinguished from the legacy scripts;
- the new project quote is not USD 0;
- project status is not `ACTIVE_HEALTHY`;
- any migration unexpectedly drops or truncates data;
- RLS, function grants, or storage controls fail tests.
