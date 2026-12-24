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
