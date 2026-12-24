# AXIS Six Mobility Domain Integration Architecture

- Document ID: AXIS-MOBILITY-INT-006
- Version: 1.0
- Date: 24 December 2026
- Status: Proposed integration baseline — subject to technical, security and domain validation
- Domains: Aviation, Maritime, Railway, Heavy Equipment, Public Transport, Micromobility

## 1. Purpose

This document defines how the 18 first-party mobility-domain Skills are represented as versioned packages and connected to the existing AXIS Skills Registry, Skills Runtime, Policy Engine, Developer API and Global Compliance & Trust Infrastructure (GCTI). It describes interfaces and control flow; it is not evidence of a live production deployment.

## 2. Domain Skills

Each domain has three initial Skills:

| Domain | Skills |
|---|---|
| Aviation | Aircraft Asset & Configuration Intelligence; Aviation Maintenance Evidence Linking; Aviation Operations Disruption Intelligence |
| Maritime | Vessel Identity & Voyage Context; Maritime Port-call Coordination Intelligence; Maritime Maintenance & Inspection Evidence |
| Railway | Rail Asset Condition Intelligence; Railway Maintenance Possession Planning; Railway Service Disruption Intelligence |
| Heavy Equipment | Heavy Equipment Asset & Configuration Intelligence; Heavy Equipment Maintenance & Predictive Context; Heavy Equipment Site Utilisation Intelligence |
| Public Transport | Public Transport Fleet Availability Intelligence; Public Transport Service Performance Intelligence; Public Transport Accessibility Evidence |
| Micromobility | Micromobility Device Identity & Health Context; Micromobility Shared Fleet Operations Intelligence; Micromobility Parking & Charging Evidence |

Each package contains a manifest, domain-specific input and output JSON Schema files, Skill documentation, source and unit tests. All manifests begin at lifecycle `draft`; commercial use is not granted.

## 3. Integration components

1. **Domain package catalog** — `services/mobility-domain-integration/src/catalog.py` scans the six domain directories, validates manifests against the canonical AXIS manifest schema, resolves the input/output schema references and creates deterministic in-memory ZIP packages.
2. **Skills Registry** — `services/skills_registry` validates metadata and registers immutable tenant-scoped versions. Registration requires an authenticated principal, `skills.registry.write` authorisation, a trusted tenant transaction adapter and same-transaction audit writer.
3. **Package integrity verifier** — validates ZIP structure and checks exact package and canonical manifest SHA-256 digests against trusted expected values. It does not execute, install, extract or certify package code.
4. **GCTI / Skills Policy Engine** — evaluates tenant identity, scopes, data classifications, quotas, commercial policy, cost and human-approval evidence. Deny by default; policy and audit adapters must be trusted and durable.
5. **Skills Runtime** — resolves immutable tenant-bound registry metadata and package bytes, revalidates manifest and hashes, enforces `approved_for_testing` lifecycle and human approval, and delegates to an independently operated sandbox adapter.
6. **Developer API Gateway** — authenticates the request, binds tenant and actor from the verified principal, enforces scope and idempotency, validates request/response contracts and returns a no-store response with request correlation.
7. **Evidence and audit** — records package hashes, manifest hash, source commit, tenant, actor, approval reference, policy decision, execution correlation and outcome through the trusted durable audit/evidence service.

## 4. Request / registration flow

### Package registration (controlled release workflow)

1. Load the canonical manifest schema.
2. Validate each Skill manifest and resolve its two schema references.
3. Build a deterministic ZIP in memory; calculate package SHA-256 and canonical manifest SHA-256.
4. Store package bytes in an immutable content-addressed package store under the package digest.
5. Register the manifest, package digest and source commit through `PostgresSkillRegistry.register_version`.
6. The Registry accepts only `draft`, `under_review` or `approved_for_testing`; release status changes require a separately governed approval workflow.
7. Preserve the package digest, manifest digest and source commit in audit evidence.

The package store and database are separate systems unless the deployment provides a transactional outbox or equivalent reconciliation mechanism. Store-before-register can leave an unreferenced immutable object if registration fails; an orphan-reconciliation process is required. Never register a package before its bytes are durably retrievable.

### Skill invocation (test environment only)

1. Client submits a bearer token, tenant-scoped request, Skill ID/version, idempotency key and input payload.
2. Developer API authenticates the token and rejects any mismatch between caller-supplied identifiers and verified principal context.
3. GCTI/Policy Engine evaluates tenant policy, required scopes, data classes, quota/cost and exact-version approval.
4. Registry returns the immutable tenant-bound manifest and package digests.
5. Runtime verifies lifecycle, manifest, package and approval reference; input schema is validated.
6. Runtime sends package bytes and constrained execution request to the external sandbox broker.
7. Output is validated against the output schema; execution and evidence events are durably audited.
8. The API returns the result with request/correlation identifiers. Retries must use the same idempotency key and payload digest.

## 5. Shared contract and trust rules

- Tenant identity is derived from the authenticated principal; a tenant field in a payload is not an authority.
- Skill IDs and versions are immutable once registered. New code requires a new version and digest.
- Network access is disabled for these 18 packages; external service dependencies are empty.
- Skills return informational results, require human review and never issue operational control.
- Evidence references must point to authorised records. Synthetic fixtures are used in tests.
- Package integrity is not publisher authentication, licence clearance, malware scanning, sandbox attestation or safety certification.
- Licence status is pending AXIS approval and `commercialUseAllowed=false`. Public repository visibility does not grant rights.
- No package is marked published. No production execution is authorised.

## 6. Domain safety boundaries

- Aviation: no airworthiness release, flight-control instruction, air-traffic clearance or certified maintenance determination.
- Maritime: no vessel control, navigation authority, seaworthiness certification or port movement clearance.
- Railway: no signalling command, train movement authority, possession authority or statutory infrastructure certification.
- Heavy Equipment: no remote machine actuation, safety-interlock override or maintenance release.
- Public Transport: no vehicle dispatch control, passenger profiling or statutory accessibility determination.
- Micromobility: no device actuation, OEM safeguard override or autonomous enforcement.

## 7. Validation status and open gates

The six-domain baseline Skills have 144 passing unit tests (24 per domain). A further integration conformance workflow validates the 18 manifests, schema references and deterministic package integrity against the existing offline verifier. Passing these tests does not demonstrate live PostgreSQL registration, API-to-policy-to-runtime integration, a real sandbox, durable evidence storage, domain certification or production readiness.

Outstanding gates:
- Inspect the integration workflow logs and resolve any failures.
- Add authenticated, tenant-bound package-store and registry adapters in a deployment environment.
- Exercise live Registry registration and read-back against PostgreSQL with forced RLS and same-transaction audit.
- Connect policy decisions to API and Runtime using exact Skill version and input digest.
- Validate the real sandbox independently (isolation, egress, resource limits, secret isolation, cleanup and idempotency).
- Add revocation, rollback, key rotation, incident response and orphan-package reconciliation tests.
- Obtain domain-expert review and applicable regulatory mapping for each domain.
- Complete independent security, privacy, legal/licensing and operational safety reviews.

## 8. Release decision

Current state: **repository-level integration baseline only**. The six domain Skills remain draft and must not be used for live operational decisions or production execution. Production release remains blocked pending all applicable gates above.
