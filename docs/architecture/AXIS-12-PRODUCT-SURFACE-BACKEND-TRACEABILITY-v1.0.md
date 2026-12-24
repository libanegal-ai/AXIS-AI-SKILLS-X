# AXIS 12 Product Surfaces — Backend Traceability v1.0

**Status:** Engineering traceability baseline; not a claim that all twelve production backends are deployed.

The generic tenant-aware gateway is `services/product_surface_gateway/`. The authenticated HTTP host exposes `GET /v1/surfaces/{surface_id}`; each route requires the exact surface permission, tenant and actor context, a configured backend adapter and a successful audit write. Missing adapters fail closed. CI exercises all twelve routes using isolated test adapters.

| # | Surface ID | Surface | Existing backend foundation | API / permission | Remaining integration gate |
|---:|---|---|---|---|---|
| 1 | `workspace` | Universal Mobility Workspace | Static prototype, same-origin API client | Host-authenticated API bridge; `workspace:read` | Production frontend, accessibility, host bootstrap and full live screens |
| 2 | `assets` | Asset Registry | PostgreSQL Asset Registry and tenant catalogue reader | `GET /v1/assets`; `assets:read` | Authenticated create/update lifecycle and operational workflow |
| 3 | `skills` | Skills Registry & Catalogue | Immutable Skills Registry and catalogue reader | `GET /v1/skills`; `skills:catalogue:read` | Search, publishing, review, moderation and full lifecycle APIs |
| 4 | `evidence` | Evidence Vault | Append-only execution evidence and evidence reader | `GET /v1/evidence`; `evidence:read` | Object storage, scanning, signed attestations and retention controls |
| 5 | `runtime` | Skills Runtime | Execution engine, sandbox interfaces, recovery coordinator | `runtime:read` | Hardened deployed isolation, production resource enforcement and receipt verifier |
| 6 | `agents` | Agent Orchestration | 16 governed agent workflows and orchestrator | `agents:read` | Durable scheduler, multi-step workflow persistence and runtime integration |
| 7 | `gcti` | GCTI Trust Console | Signed tenant context, policy decisions, quota, audit and recovery | `gcti:read` | Full policy authoring UI, jurisdictional packs and operational governance |
| 8 | `intelligence` | Mobility Intelligence | 30 deterministic baseline algorithms and domain Skills | `intelligence:read` | Expert-validated models, domain evaluation, approved data and live connectors |
| 9 | `marketplace` | Marketplace | Rights-gated listings, usage metering and finance bridge | `marketplace:read` | Publisher portal, moderation, production tax/fee services and commercial approvals |
| 10 | `payments-finance` | Payments & Finance | Signed webhook contracts, payment subledger, finance journals, payout receipt gate and reconciliation | `finance:read` | Live provider/bank integration, actual payout execution, accounting and legal acceptance |
| 11 | `developer` | Developer Platform | Developer API gateway and prototype developer panel | `developer:read` | Published SDK/CLI, developer portal, key management, rate limits and support |
| 12 | `operations` | Operations & Analytics | Infrastructure resilience API, HTTP metrics and Kubernetes alert templates | `operations:read` | Cluster deployment, full telemetry, alert routing, backups/DR and SLO ownership |

## Integration rules

1. Every production adapter must use the authenticated host's tenant and actor context; never accept a caller-selected tenant as authoritative.
2. Each adapter must enforce the surface permission and its own narrower service permissions.
3. Each write-capable service must commit domain data, idempotency and audit evidence atomically.
4. Read endpoints must be bounded, no-store where sensitive, and avoid cross-tenant cache keys.
5. Demo/synthetic data must never be presented as live production records.
6. Safety-sensitive and financial actions remain separately gated by domain authority, explicit approval and provider verification.

## Completion evidence

- Gateway implementation: `services/product_surface_gateway/src/gateway.py`.
- Authenticated WSGI integration: `services/infrastructure-http-host/src/wsgi_app.py`.
- Composition: `services/infrastructure-http-host/src/composition.py`.
- Twelve-route tests: `services/infrastructure-http-host/tests/test_wsgi_app.py`.
- Surface adapter tests: `services/product_surface_gateway/tests/test_gateway.py`.
- Exact-commit CI evidence: [AXIS Completion Release Conformance](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51624047953).

A passing adapter-contract test is not proof that a real backend, provider or production environment has been connected.
