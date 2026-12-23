# AXIS Road Vehicle Data Repository & Evidence Ledger v0.1.0

**Status:** Reference implementation; not production approved.

This service persists the output of the read-only Road Vehicle Data Intelligence Pipeline. It stores batch metadata, normalized observations, provenance/permission declarations and evidence metadata. Evidence bytes are not stored in PostgreSQL; only an opaque object key and SHA-256 digest are recorded for a separately approved object-storage integration.

## Security contract
- Caller must supply an authenticated AXIS `AuthenticatedPrincipal`.
- `road.data.persist` permission is checked by the shared AXIS authorization service.
- Tenant and actor identifiers are taken from the authenticated principal, never request JSON.
- Host `transaction_for_tenant` must install trusted transaction-local tenant/actor context and use a non-owner DB role without `BYPASSRLS`.
- `audit_append` must write through the same database connection/transaction. A failed audit must roll back the data write.
- PostgreSQL migration enables and forces RLS and append-only triggers. A DBA must review migration ordering, grants, indexes and rollback before execution.

## Evidence and permission limits
A `caller_declared_granted` permission state is retained as a declaration only. This repository does not independently validate legal authority, consent, licences, source authenticity, measurement truth or the right to retain data. The host must validate the underlying permission and apply retention/deletion obligations before persistence. Do not ingest third-party material without documented permission for the intended commercial use.

## API
- `batch_put(principal, now, processed_batch)` — idempotently persist one pipeline result.
- `batch_get(principal, now, request_id)` — retrieve one tenant-local batch.
- `batch_list(principal, now, asset_ref, limit)` — list recent batches for an asset.
- `evidence_register(...)` — append metadata for a separately stored evidence object.
- `evidence_list(...)` — list evidence metadata for a tenant-local batch.

## Validation
Tests use fake DB-API connections. They do not prove PostgreSQL RLS, migration correctness, transaction isolation, live audit integration or production security. No live database or object storage has been configured.
