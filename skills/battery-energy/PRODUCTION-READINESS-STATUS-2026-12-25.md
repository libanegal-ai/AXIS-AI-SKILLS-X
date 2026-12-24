# AXIS Battery & Energy Skills — Production Readiness Record

**Assessment date:** 2026-12-25  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`  
**Branch:** `production-readiness/axis-battery-skills-2026-12-25`  
**Decision:** **NOT APPROVED FOR PRODUCTION OR PUBLIC COMMERCIAL RELEASE**

This record captures a fresh read-only inspection of the repository and the Render resources already provisioned for the AXIS Battery Skills work. It is not a security certification, legal opinion, battery safety case or release approval.

## 1. What exists

- 16 Battery & Energy Skill packages are present in `skills/battery-energy/`.
- The API, WSGI adapter, OIDC validation components, signed tenant-context components, PostgreSQL repository interfaces and browser dashboard exist in source.
- The API composition is intentionally fail-closed. It requires trusted host-provided identity, membership, permissions, signing-key, database transaction and evidence adapters.
- The dashboard is a reference API client. It is not itself the Skills execution backend.
- The repository's latest recorded 16-Skill Production Matrix result is green on commit `d2c0cb6`. Other previously recorded SBOM/security/conformance results refer to earlier commits and must not be represented as fresh checks on a release candidate.

## 2. Live Render inspection

| Resource | Observed state | Production implication |
|---|---|---|
| Web service `axis-battery-skills-platform` | Free plan; Python; Singapore; live service | Live status alone does not prove Skills API readiness |
| Configured start command | `gunicorn your_application.wsgi:application --bind 0.0.0.0:$PORT` | Placeholder target; not the repository's verified Battery API entrypoint |
| Health check | `/healthz` | A health response does not prove API/auth/database/Skill operation |
| Service environment variables | No variables returned by the service environment audit | Required API configuration is not present in the service-level environment |
| PostgreSQL `axis-battery-staging-db` | Available; PostgreSQL 16; free; Oregon | Staging database only; do not use as durable production storage |
| PostgreSQL expiry | 2027-01-23 | Free database is temporary and must not be treated as production persistence |
| PostgreSQL external IP allowlist | Empty | External connector SQL diagnostics are blocked; Render-internal service networking is a separate path |
| Render service source | GitHub repository, branch `main`, root directory empty | Confirm service build/start settings against the intended Battery dashboard/API before changing them |

No database password, connection string, OIDC issuer/audience, KMS key, production object-store account or verified host-factory module was supplied or confirmed in this inspection. Secrets must be entered only in the hosting provider's secure environment settings, never committed to Git or pasted into chat.

## 3. Skills rights and lifecycle audit

All 16 inspected manifests identify their lifecycle as `draft`.

- 14 manifests explicitly set `commercialUseAllowed: false`.
- 2 manifests do not expose a `commercialUseAllowed` value in the inspected manifest schema; absence is not commercial permission.
- Security review status is not established as approved across the package set.
- Each Skill's LICENSE and all third-party dependencies, datasets, examples and assets still require a documented rights/provenance review for the intended distribution and commercial use.

Do not change manifest flags or relicense packages merely to pass a release gate. Commercial distribution must remain disabled until the rights holder has documented permission for each included component and any licence conditions have been satisfied.

## 4. Work required before a production deployment

### A. Hosting and runtime
- Replace the placeholder start command only after a real host-composition module has been implemented and tested.
- Add a pinned, reproducible production dependency set and a verified build/start configuration for the correct dashboard/API service.
- Configure environment values through the hosting provider's secret manager.
- Separate staging and production resources. Do not promote the expiring free PostgreSQL instance to production.

### B. Identity and access
- Configure an actual OIDC issuer and API audience.
- Implement and test a bounded HTTPS JWKS fetcher with issuer allow-listing, redirect restrictions, timeouts and key rotation.
- Connect authoritative account, active tenant membership and permission stores.
- Verify MFA/session policy, tenant isolation, access denial and token expiry with integration tests.

### C. Database and evidence
- Provision durable production PostgreSQL with TLS verification.
- Apply the documented migrations in order using a DBA/migration identity.
- Create a runtime database role that is not table owner, not superuser and has no RLS bypass.
- Verify signed tenant context, row-level security, append-only audit behaviour, backup/restore and point-in-time recovery.
- Configure controlled object storage and tenant-scoped evidence access; the current dashboard only submits evidence metadata.

### D. Signing, operations and security
- Integrate a real KMS-backed signing-key provider with rotation and revocation.
- Add monitoring, alerting, redacted structured logs, rate limits, ingress controls, incident response and rollback.
- Complete independent security review, dependency/SBOM review, secret scanning and load/reliability tests on the exact release commit.

### E. Battery-domain and commercial controls
- Validate each Skill with representative, lawfully licensed or permissioned data and qualified battery-domain reviewers.
- Keep chemistry-, pack-, BMS- and application-specific interpretations; do not introduce universal battery safety thresholds.
- Keep outputs informational and human-reviewed. Do not control batteries or replace BMS/protection electronics, manufacturer controls or accredited laboratories.
- Close rights clearance, publisher terms, payment/tax/refund/reconciliation and customer-support controls before public sales.

## 5. Release acceptance checklist

A production release may be considered only when every item below has linked, reviewable evidence tied to the exact release commit:

- [ ] All required CI workflows pass on the release commit.
- [ ] 16 Skills pass package, schema, interface, unit and integration tests.
- [ ] Independent security review is complete and critical/high findings are resolved.
- [ ] All 16 Skills and every bundled dependency/data/content asset have documented distribution and commercial rights.
- [ ] Battery-domain validation and qualified reviewer sign-off are complete.
- [ ] OIDC, tenant membership, permission and MFA/session controls pass integration tests.
- [ ] Production KMS signing, key rotation and revocation are verified.
- [ ] Production PostgreSQL migrations, RLS, least privilege, audit, backup and restore are verified.
- [ ] Evidence object storage and authorisation are verified.
- [ ] Monitoring, incident response, load/reliability and rollback rehearsals pass.
- [ ] Legal/commercial operating controls are approved.
- [ ] Product owner and independent reviewers sign the release decision.

## 6. Current release boundary

**Current state: engineering foundation and reference dashboard; not a production SaaS deployment.**

The safe next deployment target is an isolated staging environment after the real host adapters and service configuration are implemented. The present free database is temporary and should be used only for non-production testing. No live customer data, payments, safety-critical workflow or public commercial Skill listing should be enabled before all release gates are closed.
