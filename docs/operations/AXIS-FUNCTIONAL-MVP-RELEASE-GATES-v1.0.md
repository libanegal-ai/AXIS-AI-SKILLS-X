# AXIS Functional MVP — Release Gates and Deployment Runbook

**Version:** 1.0  
**Status:** Engineering release checklist — not production approval  
**Applies to:** AXIS Universal Mobility prototype, infrastructure API, identity gateway, Skills governance and execution services.

## 1. Current delivery boundary

The repository contains an interactive static prototype, an authenticated browser API client contract, an infrastructure WSGI application, tenant-aware identity and signed database-context components, PostgreSQL governance primitives, Skill orchestration and execution-recovery components.

The prototype can load tenant-scoped Asset Registry, Skills Catalogue and execution-evidence metadata through authenticated read APIs when the host injects the trusted OIDC token and tenant providers. If the host is absent, these screens explicitly use synthetic demo records. Marketplace, finance and Skill execution remain demonstration-only.

| Capability | Current implementation boundary |
|---|---|
| Prototype workspace | Static UI; synthetic data; session-only demo interactions |
| Browser API client | Same-origin calls; injected access-token and tenant providers; no browser token persistence |
| Infrastructure API | Authenticated event intake, graph snapshot publication, resilience summary and impact reads |
| Identity | Injected OIDC verifier and authoritative account, membership and permission adapters |
| Tenant database context | Signed transaction-local context; requires deployment KMS/secret provider |
| Skills registry | Immutable tenant-scoped Skill version metadata and lifecycle constraints |
| GCTI / quota / evidence | PostgreSQL policy decisions, quota reservation/settlement and evidence records |
| Execution recovery | Recovery case, lease, inspection and review workflow; runtime receipt verification remains an injected trusted host contract |
| Marketplace / payments | Design and governance foundations; no production payment rail or settlement partner connected |

## 2. Browser-to-API contract

The prototype loads `./axis-api.js` before user interaction. A trusted application host may inject `window.AXIS_AUTH` with asynchronous `getAccessToken()` and `getTenantId()` methods. This is a host contract, not an OIDC login implementation.

The client sends:
- `Authorization: Bearer <short-lived access token>`
- `X-Axis-Tenant-ID: <active tenant UUID>`
- `credentials: same-origin`, `cache: no-store`, `redirect: error`

The identity gateway reads `HTTP_X_AXIS_TENANT_ID`, validates the selected tenant against authoritative active membership and derives permissions from server-side identity records. The client must not be treated as an authorization boundary.

Implemented HTTP routes:
- `GET /healthz` — unauthenticated process liveness only.
- `GET /v1/assets` — tenant-scoped asset identity metadata; requires `assets:read`.
- `GET /v1/skills` — tenant-scoped immutable Skill version metadata; requires `skills:catalogue:read`.
- `GET /v1/evidence` — tenant-scoped append-only execution evidence metadata; requires `evidence:read`.
- `GET /v1/infrastructure/resilience/summary` — authenticated tenant-scoped read.
- `GET /v1/infrastructure/resilience/impact?asset_ref=...` — authenticated tenant-scoped read.
- `POST /v1/infrastructure/events` — authenticated, bounded event intake.
- `POST /v1/infrastructure/graph-snapshots` — authenticated graph publication with step-up controls.

A healthy `/healthz` response does not prove database connectivity, OIDC availability, KMS availability, queue health, downstream connector health or production readiness.

## 3. Production deployment gates

Every gate below must be completed and evidenced before production traffic is enabled.

### Identity and access
- Configure a real OIDC issuer, API audience, approved signing algorithms and JWKS endpoint.
- Validate issuer, audience, signature, expiry, not-before, subject, authentication time and MFA claims.
- Implement and test authoritative account, tenant-membership, tenant-status and permission adapters.
- Define tenant invitation, suspension, offboarding, session revocation and break-glass procedures.
- Enforce TLS, secure headers, rate limits, request correlation and bounded authentication failures.

### Database and cryptographic context
- Provision PostgreSQL with separate owner, migration, application, GCTI writer and recovery-worker roles.
- Apply and verify migrations in order in a controlled staging environment.
- Confirm FORCE ROW LEVEL SECURITY and least-privilege grants for every tenant table.
- Integrate a real KMS/HSM or approved secret manager; no signing key may be embedded in source, browser assets, logs or environment files committed to Git.
- Test key rotation, revocation, outage behaviour, transaction rollback and restore from backup.
- Run live tenant-isolation and concurrency tests using the actual production role model.

### Runtime and execution recovery
- Implement an isolated Skill runtime with resource, time, filesystem, network and syscall limits.
- Verify Skill package provenance, immutable digest, lifecycle approval and execution policy before dispatch.
- Implement cryptographic verification of runtime receipts in a trusted host adapter.
- Run the recovery coordinator on a controlled scheduler with leases, alerting and manual review.
- Prove duplicate requests cannot dispatch twice, settlement failures are reconciled and unknown outcomes never trigger blind redispatch.
- Keep external side effects disabled until separate domain-specific approvals and safety cases exist.

### Frontend and product services
- Replace all synthetic prototype data with authenticated, tenant-scoped APIs before labelling a screen live.
- Extend the Asset Registry, Skills Catalogue and Evidence Vault beyond current read APIs with governed write workflows, pagination, retention, audit and tenant isolation.
- Add server-side validation, schema versioning, idempotency, retention and audit for every write operation.
- Implement marketplace publisher onboarding, licence review, pricing, tax, refunds, fraud controls and accounting before accepting payment.
- Integrate a payment provider only after legal entity, merchant underwriting, payout and settlement arrangements are approved.

### Operations, privacy and assurance
- Deploy behind a managed TLS reverse proxy and hardened WSGI/ASGI server with health/readiness separation.
- Add central logs, metrics, traces, alerting, incident response, on-call ownership and change management.
- Define backup RPO/RTO, disaster recovery exercises, data retention and deletion workflows.
- Complete privacy impact assessment, threat model, penetration test and independent security review.
- Complete domain-specific validation and human-oversight procedures for safety-sensitive workflows.
- Obtain legal, regulatory, contractual and data-owner approvals for each real connector and data source.

## 4. Staging acceptance tests

A staging release candidate must demonstrate:
1. OIDC token verification against the real test issuer.
2. Cross-tenant requests are denied even when a caller changes the tenant header.
3. Revoked membership and permissions take effect within the documented revocation window.
4. Signed tenant context is installed transaction-locally and tampering fails closed.
5. Database RLS prevents tenant A from reading or mutating tenant B data under the real application role.
6. Quota reservation and idempotency remain correct under concurrent requests and rollback.
7. Execution recovery never redispatches an operation with an unknown or already completed outcome.
8. Every published evidence record has an immutable digest and traceable actor, tenant and timestamp.
9. Browser UI contains no secrets and does not persist access tokens in localStorage or sessionStorage.
10. All critical workflows have automated tests, observability and an owner-approved rollback procedure.

## 5. CI and evidence discipline

Use GitHub Actions as the source of truth for test status. A queued or pending workflow is not a pass. A cancelled workflow is not a pass. Record the exact commit SHA, workflow run URL, job result and relevant logs for every release candidate.

The following local checks are available:
```sh
node --test tests/mvp-api/*.test.cjs
python -m unittest discover -s tests/prototype -p 'test_*.py' -v
```

Service-specific unit and live PostgreSQL workflows must also be run. A passing unit test does not substitute for live integration, load, penetration, safety or independent assurance testing.

## 6. Release decision

Until all gates are evidenced, classify the deliverable as **Functional MVP engineering baseline / staging candidate**, not a production service. Do not claim regulatory certification, safety assurance, independent verification, production security approval, live marketplace capability or production payment processing.

Release owner must sign off each gate with evidence links, date, scope, exceptions and rollback authority.
