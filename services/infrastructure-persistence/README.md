# AXIS Infrastructure PostgreSQL Persistence

Tenant-scoped PostgreSQL persistence adapters for validated infrastructure graph snapshots and authorised source events.

## Components
- Migration `migrations/001_infrastructure_snapshots_and_events.sql` creates snapshot and source-event tables with forced Row-Level Security.
- `PostgresInfrastructureGraphStore` persists and loads the latest graph snapshot for an authenticated UUID tenant.
- `PostgresConnectorEventStore` persists authorised connector events with atomic tenant/source/idempotency uniqueness.
- All DB connections, transaction factories, tenant mapping and signed identity context are injected by the host.

## Production requirements
1. Provision `axis_current_tenant_id()` from the trusted signed identity context; do not use caller-settable tenant GUCs in production.
2. Create a dedicated non-owner, non-superuser, non-BYPASSRLS runtime role and grant only required table privileges.
3. Inject a transaction factory that opens a transaction and installs verified tenant context before any query.
4. Resolve connector tenant references through a trusted source registry, not event body claims.
5. Enable TLS, encryption at rest, backups, retention/deletion controls, audit, monitoring, rate limits and credential rotation.
6. Validate migrations and RLS with live PostgreSQL negative tests before production.

No PostgreSQL driver, credentials, network connection, production role provisioning or live database integration is included. Unit tests use fake DB-API cursors and establish adapter behaviour only.

## Live signed two-tenant RLS integration test

`tests/integration/live_signed_two_tenant_rls.sql` applies the production
signed-context migration and infrastructure persistence migration to PostgreSQL
16, provisions a CI-only HMAC key and a non-owner/non-BYPASSRLS application
role, then verifies:
- Tenant A and tenant B use distinct valid signed transaction contexts.
- Each tenant reads only its own graph and event rows.
- Cross-tenant graph and event inserts are rejected by forced RLS.
- Tampered HMAC context resolves no tenant and cannot read protected rows.
- The application role cannot bypass RLS.

The key and database are test fixtures only. This test does not provision
production secrets, roles, grants, identity-provider trust, or deployment.
