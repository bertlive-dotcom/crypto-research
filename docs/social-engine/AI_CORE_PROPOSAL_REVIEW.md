# Sprint 0 — AI CORE proposal review

Date: 2026-12-09
Sources found in the user's Library:
- `AI_CORE_Proposta_Comercial.pdf` (Catalan, 12 pages)
- `AI_CORE_Commercial_Proposal_EN.pdf` (English, 13 pages)

## What the documents establish

The proposals describe AI CORE as a **target product vision and conceptual/technical proposal**, not as evidence of a deployed implementation. They explicitly state that the described features and integrations must be validated through discovery, a pilot and client validation.

The target architecture is layered:
1. Experience and control.
2. Orchestration.
3. Specialised agents.
4. Models and tools.
5. Data and observability.
6. Infrastructure.

The initial agent roles are Research, Planning, Writing and Review. External-impact actions—including publishing content—require explicit permissions and approvals.

The proposed architecture is hybrid (local + cloud). The document gives examples such as an Apple Silicon Mac mini, Docker Compose, local models, private VPN, GitHub, Supabase and a cloud hosting service. These are examples in the proposal, not verified deployed components.

The proposal identifies modular applications including AI CORE Core, Research & Knowledge, Market Intelligence / Crypto Research, Market Scanner & Paper Trading, workflow automation and integrations.

## Relevance to the Social Engine

The social publishing module should be designed as a specialised AI CORE module, not as a separate autonomous system:
- AI CORE orchestration owns task state, permissions, audit trail and approval policy.
- Research, Planning, Writing and Review roles can prepare, validate and package content.
- A provider adapter (Metricool, Zernio or another compatible service) should be replaceable.
- Publishing remains a controlled external action and must require the configured approval gate.

This is consistent with the proposal's stated human-oversight and least-privilege principles.

## What remains unverified

The proposals do not identify:
- The actual source-code repository or local workspace.
- The deployed runtime, current service topology or container configuration.
- Existing APIs, database schemas, secrets management or authentication implementation.
- Which of the proposed modules are already implemented versus only planned.
- Current production endpoints or deployment process.

## Discovery conclusion

The proposals are useful architecture references, but they are not the implementation source. Do not start integration coding or assume a proposed technology is already deployed until the actual AI CORE workspace/repository is located and inspected.
