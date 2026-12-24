# AXIS Functional MVP Integration Boundary v0.1

## Purpose
Defines the first frontend-to-backend integration boundary for AXIS. It is limited to backend routes already present in the repository. It does not claim that the browser UI is connected or that the service is deployed.

## Existing route contract
| Method | Route | Purpose | Required authorisation |
|---|---|---|---|
| GET | /healthz | Process liveness only | Public liveness only |
| GET | /v1/assets?limit=50&offset=0 | Tenant-scoped cross-domain asset identity catalogue | assets:read |
| GET | /v1/evidence?limit=50&offset=0 | Tenant-scoped immutable execution evidence metadata | evidence:read |
| GET | /v1/skills?limit=50&offset=0 | Tenant-scoped registered Skill metadata catalogue | skills:catalogue:read |
| GET | /v1/infrastructure/resilience/summary | Tenant-scoped resilience summary | infrastructure:read |
| GET | /v1/infrastructure/resilience/impact?asset_ref=... | Tenant-scoped impact view | infrastructure:read |
| POST | /v1/infrastructure/events | Ingest authorised infrastructure event | infrastructure:ingest |
| POST | /v1/infrastructure/graph-snapshots | Publish dependency graph snapshot | infrastructure:publish plus recent MFA |

Authoritative host implementation: services/infrastructure-http-host/src/wsgi_app.py, composed by services/infrastructure-http-host/src/composition.py.

## Browser API client
apps/axis-universal-mobility-prototype/axis-api.js is a same-origin client. It receives short-lived bearer tokens and active tenant context from an authenticated host; sends Authorization Bearer and X-Axis-Tenant-ID (mapped to HTTP_X_AXIS_TENANT_ID by the WSGI server); uses same-origin credentials, no-store caching and redirect rejection; does not persist credentials or allow arbitrary URL execution. It exposes the three catalogue routes and the five infrastructure/liveness routes above.

## Integration status
This is a reusable API adapter, not a completed login experience. The current prototype UI still uses synthetic browser-session records and its demo execution simulation. The prototype Developer page exposes optional API health, resilience-summary, Asset Registry, Skills Catalogue and Evidence Vault controls. The Asset, Skills and Evidence pages can load tenant-scoped records when the authenticated host is configured. Evidence is metadata only; no file upload or verification is implied. Marketplace, finance and Skill execution remain demo-only. Live Skill execution must remain disabled.

The host composition root creates the asset and Skills catalogue adapters using the same signed tenant transaction factory as infrastructure persistence. Asset identities are append-only in `axis_universal_assets` with forced RLS. Skill catalogue reads use the immutable `axis_skill_registry_versions` table. The Asset Registry migration requires identity migrations 001-003; the Skills catalogue uses migration 004 and index migration 007; Evidence Vault reads the append-only evidence ledger created by migration 005. The APIs are read-only and do not claim ownership, technical condition, certification or permission to execute a listed Skill.

## Required next implementation gates
1. Deploy the WSGI application behind a supported production server and TLS ingress.
2. Connect a real OIDC issuer, JWKS rotation, account membership and permission service.
3. Connect PostgreSQL with production grants, migrations and signed tenant transaction context.
4. Connect approved infrastructure source systems through owner-authorised read-only connectors.
5. Wire dashboard read states to summary and impact APIs with loading, empty, stale and error states.
6. Add authenticated end-to-end tests against disposable PostgreSQL and a real OIDC test issuer.
7. Complete independent security review, privacy assessment, runbooks, backups, restore drills and SLO monitoring.

## Safety and evidence
Routes are read-oriented or evidence-ingestion oriented. They do not issue commands to vehicles, aircraft, vessels, trains, machinery, energy systems or public infrastructure. Human review and domain-owner authority remain mandatory. healthz is process liveness only, not a production-readiness attestation.


## Release gates
See [AXIS Functional MVP Release Gates and Deployment Runbook](../operations/AXIS-FUNCTIONAL-MVP-RELEASE-GATES-v1.0.md) for staging acceptance criteria and production blockers.
