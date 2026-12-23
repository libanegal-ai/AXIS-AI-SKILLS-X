# AXIS Road Asset Identity Engine v0.1.0

Status: **reference implementation — not production approved**.

A tenant-scoped, permission-gated identity registry for road vehicles and their components. It reuses the existing AXIS identity principal and RBAC/ABAC policy; it does not create a second authentication system.

## Scope
- Register and retrieve a vehicle asset using a tenant-local asset reference.
- Record configuration snapshots as append-only, versioned records.
- Register component identity and lifecycle association.
- Preserve source/provenance declarations and a canonical SHA-256 digest of each submitted record.
- Append an audit event through a host-provided adapter in the same database transaction.

## Trust boundary
The caller must supply an `AuthenticatedPrincipal` produced by the existing AXIS OIDC adapter. The service authorises each operation using `services/identity/src/authorization.py`. Tenant identity is taken only from that principal. The transaction factory must install trusted transaction-local `axis.tenant_id` and `axis.actor_id` settings; never derive them from request JSON. The application DB role must be non-owner and must not have BYPASSRLS.

## Database
Migration `001_road_asset_identity.sql` expects the existing identity migration functions `axis_current_tenant_id()` and `axis_current_actor_id()`, and the existing tenant/account tables. A DBA must review migration ordering, grants, RLS policies, indexes and operational rollback before deployment.

## Tests
Run from the repository root:

```bash
PYTHONPATH=services/secure-runtime/src:services/identity/src:services/road_asset_identity/src python -m unittest discover -s services/road_asset_identity/tests -v
```

Tests use fake DB-API adapters. They do not prove PostgreSQL RLS behaviour or production security. No live database, OEM connector, VIN decoding service or external dataset is included.

## Safety and evidence limits
AXIS stores identity assertions and provenance; registration does not prove ownership, authenticity, roadworthiness, inspection completion or regulatory compliance. AI must not issue control commands or replace OEM safety systems, statutory inspections or human decisions. External specifications, datasets and software are excluded unless documented rights expressly permit the intended use.
