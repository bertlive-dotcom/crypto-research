# AI CORE Social Engine — Test and Acceptance Plan
Status: Sprint 0 plan. No live credentials or social accounts required.

## A. Domain and contract tests
- Validate required fields and enum values for every logical entity.
- Reject unknown brand/account references.
- Enforce unique provider destination and idempotency key constraints.
- Ensure timestamps are UTC and analytics retain source attribution.
- Verify content hash changes when canonical content or destination-specific variant changes.

## B. Approval and autonomy tests
- Default policy result is REVIEW_REQUIRED.
- Explicit allowlist + valid low-risk content may return AUTO_ALLOWED.
- Investment/market analysis always requires human review in v1.
- New platform, new media, unusual volume and policy uncertainty require review.
- BLOCKED content cannot be published, including through agent retries.
- Rejected or expired approvals cannot authorize publication.
- Approval is bound to content hash; edited content invalidates prior approval.
- Approval is bound to brand and destination set; adding a destination requires re-evaluation.

## C. Provider adapter contract tests (mocked)
- Connection validation reports missing scopes without exposing credentials.
- Provider status mapping covers success, queued, rate-limited, auth failure and permanent validation failure.
- Idempotency prevents duplicate logical publication after timeout/retry.
- Retry policy is bounded and only retries transient failures.
- Cancellation and status reconciliation handle race conditions.
- Webhook signature failure and replayed event are rejected.
- Unknown provider event types are safely quarantined and logged.

## D. Multi-brand and multi-platform tests
- A brand cannot publish through another brand's account.
- Platform variants are validated independently.
- Required media constraints are enforced per platform and format.
- One failed destination does not erase successful destinations.
- Timezone and scheduled-time conversions are deterministic.

## E. Security and privacy tests
- No secret values in logs, error messages, audit records or client responses.
- Least-privilege scope verification.
- Webhook signature verification and replay protection.
- Access control between brands and reviewers.
- Media URL expiry/access checks.
- Retention/deletion behavior and personal-data minimization documented.

## F. Observability tests
- Correlation ID links policy decision, approval, provider request, webhook and final state.
- Metrics include provider, platform, outcome, latency and retry count.
- Alert on repeated auth errors, rate limits, unexpected spend and publication failure spikes.

## Sprint 0 exit criteria
- Brand/channel inventory recorded.
- Existing Metricool workflows documented.
- Zernio API v2 guide and provider terms reviewed.
- Data contracts reviewed and accepted.
- Threat/risk checklist completed.
- Test plan accepted.
- No production changes, live account connections or publication performed.

## Production gate (future)
Requires explicit user approval after sandbox evidence, security review, cost review, rollback plan, operational runbook and successful acceptance tests.
