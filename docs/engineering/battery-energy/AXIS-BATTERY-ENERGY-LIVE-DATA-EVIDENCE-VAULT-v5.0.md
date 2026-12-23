# AXIS Battery & Energy Live Data Integration & Evidence Vault v5.0
Document ID: AXIS-BEI-LIVE-005  
Status: Reference integration services; host adapters and production deployment required  
Date: 23 December 2026

## 1. Scope
v5.0 adds two independently testable host-integration boundaries:
- Evidence Vault: controlled quarantine, content hashing, malware/content scanner gate, promotion to a tenant-scoped opaque object key, metadata registration and rollback.
- Telemetry ingress: signed-source verification callback, tenant/source and asset authorisation, event timestamp validation, explicit measurement units, idempotency and append/audit callbacks.

## 2. Evidence Vault flow
1. Caller is authenticated by the host and has `battery.evidence.upload`.
2. API host passes bytes and declared media type; no URL fetch is supported.
3. Service enforces media allowlist and configured maximum byte size, computes SHA-256 itself.
4. Blob is written to quarantine using opaque generated key.
5. Injected scanner must return exactly `clean`; infected, unavailable or any other verdict fails closed.
6. Object store promotes the quarantined object; repository stores metadata and digest only.
7. On failure, service attempts to delete the quarantined object. Host must reconcile any failed cleanup.
8. Response says scan_state clean, but verification_state remains not_verified: malware scanning is not source authentication or proof that measurements are true.

Required host adapters: encrypted object store with tenant isolation, scanner, repository, audit sink. Production adapter must implement atomic/conditional create, encryption, lifecycle/retention, access logging, deletion semantics and restore tests. Do not expose raw object-store keys as public download URLs.

## 3. Telemetry ingress
The ingress accepts a bounded signed JSON envelope only. The host supplies signature verification, tenant/source membership, asset authorization and one atomic persistence callback that deduplicates, appends the event and writes its audit record in the same transaction. Signature bytes are verified before JSON parsing. Event measurements retain caller-supplied values and explicit units; no unit inference, SOC/SOH derivation or device control occurs. Event IDs are deduplicated by (tenant, source, event_id). A valid signature authenticates the envelope under the host's trust policy, not the physical sensor calibration or truth of its measurements.

Required host controls: key rotation/revocation, replay cache with atomic claim, source credential lifecycle, rate limits, clock synchronisation, schema versioning, encrypted transport, append-only retention, monitoring and incident response. Do not connect directly to BMS/OEM endpoints without documented authorization and approved protocols.

## 4. Permissions
- `battery.evidence.upload` for evidence upload.
- Existing `battery.evidence.read` and `battery.evidence.register` remain separate.
- Telemetry source credentials are service identities; they are not end-user bearer tokens. Tenant and asset authorization are resolved by trusted host callbacks.

## 5. Acceptance tests
Unit tests use fake object storage, scanner, repository and identity callbacks. They cover content hash, quarantine/promotion, fail-closed scanner behaviour, rollback, permission checks, signature rejection, source/asset authorisation, duplicate event suppression, timezone, explicit units, future timestamp and non-finite measurement rejection.

## 6. Explicit limitations and production gates
No real cloud object store, malware scanner, HSM/KMS, OIDC provider, OEM/BMS live connector, production telemetry broker, PostgreSQL persistence adapter, RLS execution, API upload route, deployed dashboard or security assurance is included. These are adapter contracts/reference services only. Before production: integrate real provider adapters; perform real PostgreSQL/RLS and object-store tests; threat model upload/parser/key lifecycle; validate data retention and privacy; test failure recovery and duplicate races; perform independent penetration/security review; obtain written rights and data access permissions for every external data source. Commercial use remains subject to documented rights and permission.

## 7. CI verification
GitHub Actions run 51255702396 completed successfully. Python compilation passed and both suites passed: Evidence Vault 6/6 tests; telemetry ingress 6/6 tests (12 total). Coverage includes hashing, scanner fail-closed behaviour, quarantine rollback, permission checks, signature rejection, source/asset authorization, atomic duplicate suppression, timezone/unit validation and future/non-finite input rejection. Tests use in-memory fakes and callback stubs, not real cloud services or production infrastructure.
