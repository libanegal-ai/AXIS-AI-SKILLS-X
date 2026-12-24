# AXIS Infrastructure Resilience Read API

Framework-neutral, read-only application service exposing tenant-scoped structural resilience summaries and declared-dependency impact results.

## Routes
- `GET /v1/infrastructure/resilience/summary`
- `GET /v1/infrastructure/resilience/impact?asset_ref=<asset-reference>`

The API module returns response objects for an HTTP host to translate. It does not open sockets, authenticate users itself, or connect to a database. The host must inject a trusted principal resolver and a graph store implementing `load_snapshot(tenant_id=...)`.

## Security contract
- Tenant ID is taken only from the authenticated principal, never a query parameter.
- Requires the `infrastructure:read` scope.
- Responses set `Cache-Control: no-store`.
- No mutation routes, actuation or operational control.
- Production host must enforce OIDC, tenant authorization, rate limits, audit logging, TLS, secret management and approved data retention.

## Status
Reference implementation; unit tests do not establish production security, regulatory compliance, resilience certification or live integration.
