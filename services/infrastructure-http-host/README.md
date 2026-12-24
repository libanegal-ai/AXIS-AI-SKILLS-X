# AXIS Infrastructure HTTP Host Adapter

A bounded WSGI adapter for the infrastructure ingestion, graph publication and read-only resilience API.

## Routes
- `GET /healthz` — process/application readiness only; does not assert database or upstream health.
- `POST /v1/infrastructure/events` — authenticated, source-authorised event intake; accepted for human review.
- `POST /v1/infrastructure/graph-snapshots` — authenticated graph snapshot publication.
- `GET /v1/infrastructure/resilience/summary`
- `GET /v1/infrastructure/resilience/impact?asset_ref=...`

## Required production host controls
Inject a trusted principal resolver that validates OIDC/JWT signature, issuer, audience, expiry, revocation and tenant/actor claims. Never trust identity, tenant or scopes from request JSON or query parameters. Inject the signed-context PostgreSQL transaction factory, tenant registry resolver, source-grant store, KMS/HSM-backed signature verifier, durable audit and rate-limit adapters.

Deploy only behind a hardened WSGI server and TLS reverse proxy. Configure request timeouts, concurrency limits, body limits, trusted proxy handling, structured redacted logs, secret management, key rotation and monitoring. The adapter caps JSON bodies at 1 MiB, emits no-store/nosniff headers, and does not expose exception details.

## Explicit limitations
This is a WSGI application adapter, not a deployed service. It does not implement OIDC/JWT verification, TLS termination, DB connection pools, production source connectors, KMS, signed tenant context, rate limiting or audit infrastructure. No operational control/actuation is exposed. Source events are accepted for human review only.


## Tenant product catalogues

The composition root now constructs two read-only catalogue services using the same signed tenant transaction factory as the infrastructure graph store:

- `GET /v1/assets` — `PostgresAssetStore`, forced-RLS `axis_universal_assets`, requires `assets:read`.
- `GET /v1/skills` — `PostgresSkillCatalogReader`, immutable `axis_skill_registry_versions`, requires `skills:catalogue:read`.

The host resolves the active tenant and actor from the authenticated principal. The catalogue adapters never accept a tenant identifier from query parameters or request bodies. The Asset Registry migration requires identity migrations 001-003. The Skills catalogue reads registry migration 004; migration 007 adds its discovery index. The API is read-only; registration and lifecycle changes remain separate governed workflows.
