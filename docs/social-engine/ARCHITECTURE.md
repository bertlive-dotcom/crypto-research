# AI CORE Social Distribution Engine v1.0
Status: Sprint 0 design proposal
Branch: feature/ai-core-social-engine-sprint0
Production impact: none. This document does not authorize deployment, social-account connection, secret creation, database migration, or publication.

## 1. Goals
- Centralize social publishing workflows for all AI CORE brands.
- Support hybrid autonomy: policy-approved routine content may be automated; sensitive or high-impact content requires human approval.
- Keep provider integrations replaceable.
- Preserve Metricool as the existing editorial/analytics reference until a measured comparison supports a change.
- Keep financial analysis/trading systems separate from publishing execution.

## 2. Non-goals
- No production integration in Sprint 0.
- No live social account connection.
- No automatic publication of investment signals, financial recommendations, or market alerts.
- No replacement of Metricool in this phase.
- No direct publishing capability added to Agent-Reach.
- No changes to Supabase production, Streamlit deployment, or main branch.

## 3. Proposed components
1. AI CORE orchestration: brand context, agent identity, task routing.
2. Content intelligence: platform-specific formatting, policy checks, media validation.
3. Approval and automation engine: approval queue, policy evaluation, scheduled execution eligibility.
4. Provider adapter interface: provider-neutral contract; initial candidate Zernio, existing Metricool workflow retained.
5. Event and audit layer: delivery receipts, provider callbacks, retries, immutable audit events.
6. Analytics ingestion: normalized provider metrics; Metricool remains baseline.

## 4. Hybrid autonomy policy
- AUTO: only pre-authorized low-risk content types, approved templates, approved brand/platform combinations, within configured quotas.
- REVIEW_REQUIRED: new campaigns, editorial opinions, financial/market analysis, investment-related claims, sensitive topics, new media assets, unusual volume, or any policy uncertainty.
- BLOCKED: missing consent/rights, unverified claims, missing required media, invalid credentials, policy violation, duplicate publication, or explicit hold.
Default is REVIEW_REQUIRED. AUTO requires explicit per-brand and per-content-type allowlisting. No agent may override a BLOCKED decision.

## 5. Provider adapter boundary
The application must depend on an internal interface, not provider-specific endpoints:
- validate_connection()
- list_capabilities()
- create_draft()
- schedule_publication()
- publish_now() [only after authorization gate]
- get_publication_status()
- cancel_publication()
- fetch_analytics()
Provider-specific IDs, statuses, rate limits and errors are mapped to internal normalized types. Confirm actual endpoint support against the selected provider API version before implementation.

## 6. Security and operational requirements
- Credentials stored only in server-side secret storage; never in repository, client bundle, logs or prompts.
- Least-privilege scopes and separate credentials per environment/brand where supported.
- Webhook signature verification, replay protection and idempotent event handling.
- Idempotency key per logical publication and destination.
- Retry only transient failures with bounded exponential backoff; do not retry permanent validation/authentication failures.
- Media URLs must be time-limited or access-controlled where appropriate.
- Audit actor, brand, content hash, approval decision, policy version, provider, destination, timestamps and outcome.
- Rate and spend limits; alert on unexpected usage.
- Data retention and deletion behavior must be documented before launch.

## 7. Data ownership
AI CORE owns canonical content, approval state, policy decision, publication intent and audit history. Provider systems own provider execution identifiers and provider-side delivery details. Analytics are imported with source and retrieval timestamp.

## 8. Rollout
Sprint 0: discovery, contracts, risk review, test plan.
Sprint 1: provider-neutral domain model and queue, using mocks only.
Sprint 2: sandbox adapter and contract tests; no production accounts.
Sprint 3: approval and policy engine.
Sprint 4: dashboard and analytics reconciliation.
Sprint 5: security, operational validation and production-readiness review.
Production requires a separate explicit approval after all gates pass.

## 9. Open decisions
- Confirm all brands, channels and account owners.
- Confirm existing Metricool workflows and API/MCP permissions.
- Obtain and verify Zernio API v2 migration guide, endpoint map, supported networks, webhook authentication, limits, pricing and data-processing terms.
- Decide hosting/runtime and secret manager after inspecting AI CORE deployment architecture.
- Define retention, privacy, consent and media-rights requirements.
