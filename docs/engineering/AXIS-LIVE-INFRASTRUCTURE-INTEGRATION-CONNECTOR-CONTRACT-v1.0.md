# AXIS Live Infrastructure Integration — Connector Contract & Deployment Plan

**Document ID:** AXIS-LIIC-001  
**Version:** 1.0  
**Status:** Proposed implementation contract; no live integration approved.

## 1. Integration boundary
All external systems connect through a brokered, outbound-read-only connector boundary. Each connector is separately registered and approved for one tenant, source, purpose, asset allowlist, event allowlist, data classification, retention period and rate limit. No shared broad credentials and no direct access from AI agents to operational networks.

## 2. Canonical event envelope
The transport-neutral envelope contains tenant binding, source identity, event ID, idempotency key, event type, asset reference, timezone-aware observation timestamp, payload and cryptographic signature. The authenticated tenant context comes from the host identity layer and must match the envelope. Source signatures must be verified against a managed trust registry with key expiry, rotation and revocation.

## 3. Source-family contracts
- **BMS:** allowlisted read-only asset/telemetry points; no control points, setpoints, alarm acknowledgement or safety overrides.
- **CMMS/EAM:** read-only assets, inspections, work-order history and maintenance evidence; no creation, assignment, closure or execution of work orders.
- **IoT:** gateway-mediated, allowlisted telemetry snapshots; no device discovery, firmware, remote shell, device configuration or actuator channel.
- **GIS:** minimised site and asset location references; restrict critical-site topology and prohibit person tracking.

Each production adapter requires source-owner approval, a data-processing agreement where applicable, protocol and vendor review, test tenant, schema mapping, data dictionary, field-level classification and a documented revocation route.

## 4. Security architecture
Identity gateway → connector broker → source grant/policy resolver → signature and schema validation → idempotency store → evidence store → digital-twin normaliser. Enforce mutual authentication, mTLS where supported, KMS/HSM-backed keys, short-lived credentials, secret isolation, egress allowlists, network segmentation, quotas, bounded payloads, malware/content scanning where applicable, append-only audit, tenant RLS and monitoring. No inbound internet exposure of operational systems.

## 5. Event reliability
Use source event IDs and tenant+source+idempotency keys. Persist the event and audit evidence atomically. Duplicate identical events return the original receipt; changed payload under a reused key is a conflict requiring reconciliation. Apply bounded retries, exponential backoff, dead-letter quarantine and replay controls. Preserve source event time separately from ingestion time. Mark stale feeds explicitly; missing telemetry is not a safe state.

## 6. Rollout gates
1. Identify source owner and lawful authority.
2. Approve purpose, data classes, retention, geography and tenant boundary.
3. Obtain vendor/API documentation and written read-only permissions.
4. Build isolated adapter with allowlisted fields and events.
5. Verify signed identity and key rotation/revocation.
6. Test tenant isolation, replay, duplicate/conflicting payloads, stale feeds, schema drift, outages, rate limits and negative write-path tests.
7. Complete threat model, privacy review, penetration test and site-owner acceptance.
8. Deploy to one non-critical pilot tenant with monitoring and rollback.
9. Expand only after independent review and written change approval.

## 7. Operational safety
The integration plane must never issue control commands, change setpoints, disable alarms, operate fire systems, switch utilities, unlock doors, stop machinery, dispatch responders or create/execute work orders. Any future write workflow requires a separate product safety case, independent authority, explicit human approval and its own system boundary; it is excluded from this framework.

## 8. Status
The accompanying Python gateway is an offline reference contract with injected verifier and persistence interfaces. No vendor adapters, live network calls, credentials, production storage or production deployment are included. Passing unit tests validates reference behaviour only, not source authenticity or operational security.
