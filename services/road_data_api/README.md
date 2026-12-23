# AXIS Road Vehicle Data API & Ingestion Orchestrator v0.1.0

**Status:** API-neutral service layer/reference implementation; not production approved. This package is not an HTTP server and exposes no public network listener.

## Orchestration
1. Require the existing AXIS authenticated principal.
2. Check the tenant-local asset exists using Road Asset Identity (`road.asset.read`).
3. Run the deterministic Road Vehicle Data Pipeline (`road.data.ingest`).
4. Persist the processed batch through the Road Data Repository (`road.data.persist`).
5. Return a bounded response containing batch reference, digest, quality summary and evidence limitations.

The caller must hold the permissions required by all three services. Tenant identity is never accepted from request payloads. The orchestrator rejects a batch whose tenant or asset does not match the authenticated tenant and selected asset.

## API-neutral entry points
- `ingest_vehicle_data(principal, now, payload)` — validate asset, process and persist.
- `get_vehicle_data(principal, now, request_id)` — tenant-scoped batch read.
- `list_vehicle_data(principal, now, asset_ref, limit)` — tenant-scoped asset history.
- `register_evidence_metadata(...)` — register metadata for an evidence object already stored by a separately approved object-storage adapter. This service does not upload or fetch files.

## Trust boundaries
- Permission metadata remains `caller_declared_granted` / `NOT_INDEPENDENTLY_VERIFIED`; host must validate actual rights and retention basis.
- Asset identity remains `SUPPLIED_UNVERIFIED`.
- Evidence registration does not verify the file contents against the supplied digest; the trusted object-storage adapter must calculate and verify the digest.
- No source authenticity, measurement truth, roadworthiness, battery safety, inspection certification or legal compliance is established.
- No OEM/BMS/vendor connector, public HTTP server, vehicle actuation, or third-party data/software is included.

## Host integration contract
A future HTTP adapter must authenticate OIDC tokens using the existing AXIS identity gateway, enforce request-size/rate limits, map authenticated principals to service calls, avoid logging raw personal/vehicle data, and return stable error codes. Never trust tenant IDs or permission declarations supplied by the HTTP caller. The host must provide a transaction adapter that establishes trusted tenant/actor context and an audit writer that uses the same connection/transaction.

## Tests
Run from repository root: `PYTHONPATH=services/secure-runtime/src:services/identity/src:services/road_asset_identity/src:services/road_data_intelligence/src:services/road_data_repository/src:services/road_data_api/src python -m unittest discover -s services/road_data_api/tests -v`

Unit tests use fake service adapters. They do not validate a live HTTP gateway, PostgreSQL RLS, object storage, real identity tokens, permissions evidence or production security.
