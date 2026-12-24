# AXIS Mobility Registry–GCTI–Runtime–API Integration Plan v1.0

**Status:** Integration contract and implementation plan — not a production integration  
**Date:** 24 December 2026  
**Scope:** Six additional mobility domains and their 18 Skills  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`

## 1. Verified baseline

The six-domain conformance workflow `51599564266` completed successfully. Its seven jobs passed: six domain unit-test jobs and the `catalog-integration` job. The latter validates the 18 repository packages, manifest/schema references and deterministic package integrity.

The existing codebase also contains independently implemented components for:
- Skill manifest validation and package verification;
- tenant-scoped PostgreSQL registry operations;
- policy evaluation for permissions, data classes, MFA, cost, quotas and human approval;
- Skill execution orchestration with an injected external sandbox adapter;
- a framework-neutral Developer API gateway and a secure invocation runtime;
- append-only audit interfaces and identity/authorization primitives.

These are component-level capabilities. The six-domain catalog adapter currently validates and builds local package artifacts; it does not register them in PostgreSQL or execute them.

## 2. Integration boundary findings

The following interfaces must be reconciled before claiming an end-to-end platform path:

| Boundary | Existing implementation | Integration work still required |
|---|---|---|
| Catalog → Registry | Catalog returns manifest, schemas, ZIP bytes and SHA-256 digests | Authenticated tenant-scoped package-store adapter; registry write/readback; immutable-version conflict handling |
| Registry → GCTI | Registry validates manifest and identity authorization | Bind registry lifecycle, rights status, domain risk and tenant policy to a versioned GCTI decision record |
| GCTI → Runtime | Policy engine evaluates tenant policy, permissions, data classes, quotas and approval | Add one orchestration adapter that requires a current allow decision and atomically reserves quota before dispatch |
| Runtime → Sandbox | Execution engine accepts an injected sandbox broker and verifies package bytes | Independently reviewed sandbox service with OS/container isolation, no-egress default, resource limits, secret isolation, cleanup and timeout enforcement |
| Runtime → API | Developer API currently invokes `SecureSkillRuntime` directly | Reconcile API gateway with `SkillExecutionEngine`; do not leave a bypass around GCTI policy and registry verification |
| API/Runtime → Evidence | API and services expose audit callbacks | One durable evidence/audit contract with request, correlation, tenant, actor, input/output digests, policy decision, package digest and outcome |
| Release control | Draft and approved-for-testing lifecycle gates exist | Independent release approval, licence clearance, security/privacy review, domain expert review and rollback/revocation process |

**Important:** The current Developer API gateway and the Skills Execution Engine are separate orchestration paths. The gateway's direct use of `SecureSkillRuntime` does not by itself prove that the Skills Policy Engine or the package-verifying Skills Execution Engine has been invoked. The integration must remove this ambiguity rather than assuming the components are already connected.

## 3. Required request sequence

1. Authenticate the caller through the host's verified identity provider. Derive tenant and actor identifiers from the authenticated principal, never from untrusted request payload fields.
2. Resolve the exact immutable Skill ID and version in the tenant-scoped Registry.
3. Retrieve package bytes from the trusted package store and verify the package digest and embedded manifest digest.
4. Evaluate GCTI policy: lifecycle, rights/permission state, tenant scopes, data classifications, risk, MFA/authentication age, cost, quota and any independent human approval.
5. Atomically reserve quota and create a durable execution-intent record. A read-only quota check is not sufficient under concurrent requests.
6. Dispatch only through the approved external sandbox broker. Default to no network egress; enforce CPU, memory, time, filesystem and secret boundaries.
7. Validate output against the declared output schema and apply domain-specific safety and human-review gates.
8. Persist evidence and audit events durably. If the required audit write fails, fail closed and do not return a successful result.
9. Settle actual usage, persist the idempotent response, and make revocation/rollback state effective before any later execution.

## 4. GCTI policy decision contract

The integrated policy decision should be bound to all of the following:
- tenant ID and authenticated actor ID;
- Skill ID, immutable version, manifest digest and package digest;
- policy version and decision timestamp;
- requested scopes and data classifications;
- risk classification and required human approval;
- cost estimate, currency, quota reservation and settlement reference;
- lifecycle and licence/permission state;
- decision outcome, reason codes and audit/evidence reference.

An allow decision must be short-lived and single-purpose. It must not be reusable for another tenant, Skill version, package digest, payload digest or execution request. Any missing, stale, conflicting or unverifiable policy input must produce a denial.

## 5. Six-domain constraints

Aviation, maritime, railway, heavy equipment, public transport and micromobility Skills remain decision-support and workflow components. They must not be represented as replacing certified systems, statutory inspections, operator responsibilities or human safety decisions. High-impact and safety-sensitive outputs require domain-authorised review. Data collection must be lawful, purpose-limited and tenant-isolated.

## 6. Required integration test matrix

The end-to-end test suite must exercise, at minimum:

1. Valid package: catalog → package verifier → tenant registry → GCTI allow → sandbox → API response → durable evidence.
2. Cross-tenant registry lookup and package-store substitution: denied.
3. Manifest, package or schema digest mismatch: denied before sandbox dispatch.
4. Draft, revoked, expired or unapproved lifecycle: denied.
5. Missing/expired/mismatched human approval: denied.
6. Scope, data-classification, MFA or authentication-age failure: denied.
7. Cost, concurrent quota reservation and currency mismatch: denied without overspend.
8. Sandbox unavailable, network egress attempted, resource limit exceeded or timeout: fail closed and evidence recorded.
9. Audit/evidence store unavailable: no successful response.
10. Duplicate idempotency key with same request: same stored result; changed payload/version: conflict.
11. Revocation during queued execution: deterministic cancellation/deny semantics.
12. Tenant isolation under parallel requests and transaction rollback: no cross-tenant reads or writes.

The tests must use explicit fakes for unit tests and a separately provisioned PostgreSQL integration environment for database/RLS/transaction tests. A fake adapter passing does not prove a live database or sandbox is secure.

## 7. Release gates

No production or commercial activation until all of these are evidenced:
- live PostgreSQL registration/readback with forced RLS and same-transaction audit;
- authenticated package-store adapter and immutable package verification;
- GCTI-to-runtime policy enforcement with atomic quota reservation;
- independently reviewed external sandbox and negative egress tests;
- durable evidence/audit persistence and idempotency under failure;
- revocation, rollback, key rotation and incident-response tests;
- licence and third-party rights clearance for every shipped component;
- independent security, privacy, legal and relevant domain expert review.

## 8. Current completion statement

**Completed and CI-verified:**
- Six-domain catalog conformance and the 18 package contract checks.
- A new Skills Orchestrator composes tenant-bound Registry lookup, GCTI policy evaluation, atomic-quota adapter contract, the verified Skills Execution Engine, settlement and evidence callbacks.
- DeveloperAPIGateway now supports an injected orchestrator execution path; when configured, it bypasses the legacy direct SecureSkillRuntime handler path.
- Ten orchestrator unit tests and twelve Developer API tests passed in CI run 51600206848. The Developer API suite includes a delegation test proving the configured orchestrator path is used instead of the legacy registry/handler path.
- All eight jobs in run 51600206848 succeeded, including all six domain suites and catalog integration.

**Not yet completed:** live Registry registration/readback, production-grade atomic quota adapter, live GCTI policy store, live durable evidence store, independently reviewed external sandbox operation, database/RLS/concurrency testing and production release gates. The orchestration unit tests use fake adapters and do not prove those host services are deployed or secure.

This document records the verified boundary and defines the next implementation work. It is not a certification, regulatory opinion, safety assurance, production-readiness declaration or commercial-use permission.
