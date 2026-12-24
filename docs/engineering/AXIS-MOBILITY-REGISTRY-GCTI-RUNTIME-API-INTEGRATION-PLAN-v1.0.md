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

**Completed and CI-verified at code and PostgreSQL integration-test level:**
- Six-domain catalog conformance and the 18 package contract checks.
- Skills Orchestrator composes tenant-bound Registry lookup, GCTI policy evaluation, quota reservation, Skills Execution Engine, settlement and evidence callbacks. Developer API delegates through the injected orchestrator when configured.
- PostgreSQL Registry now has a tenant-scoped immutable version read method for orchestrator lookup.
- Added `services/skills_registry/src/postgres_governance.py`: host-injected durable GCTI decision, atomic quota, settlement and append-only evidence adapters. Added a durable GCTI policy wrapper that persists allow/deny outcomes and binds the returned decision ID to the exact tenant, actor, Skill/version and input digest.
- Added migration `005_gcti_quota_evidence.sql`: forced RLS for quota budgets, GCTI decisions, reservations and execution evidence; append-only decision/evidence triggers; idempotent quota reservation and settlement functions; deterministic evidence event keys.
- The quota functions are owned by a dedicated `axis_skills_owner` role with `NOSUPERUSER NOBYPASSRLS`; policy-decision writes are separated into a GCTI writer role. Runtime roles are not granted direct quota-budget or reservation mutation.
- Live PostgreSQL 16 CI run **51602426373 — success**. It applied migrations 004/005 and tested Registry RLS, quota reservation, replay/no double reservation, idempotency conflict, quota ceiling, settlement/replay, append-only evidence, cross-tenant read/write isolation, FORCE RLS and non-BYPASSRLS roles.
- Skills Registry CI run **51602426598 — success; 33 unit tests passed**. Includes tenant-bound Registry read and PostgreSQL governance adapter contract/policy-binding tests.
- Six-domain orchestration integration run **51601995645 — all 8 jobs passed**, including orchestrator/API delegation, catalog integration and all six domain Skill suites.
- Live Road/Skills PostgreSQL integration run **51602426610 — success**.

**Still not completed / release gates remain closed:**
- The live PostgreSQL test harness uses a CI-only GUC tenant/actor context shim. Production must use the signed identity context in identity migration 003, KMS-provisioned keys, real OIDC authentication and non-owner role grants. This CI run does not prove production identity or KMS configuration.
- The new Python PostgreSQL adapters are host-injected and unit-tested; they are not yet wired into a deployed HTTP/API host or production service composition. No production database connection or secret provisioning has been performed.
- No concurrent multi-session quota stress test, full API → GCTI → PostgreSQL quota → external sandbox → evidence end-to-end test, or failure/recovery chaos test is yet claimed.
- External sandbox isolation, network egress denial, resource limits, secret isolation and cleanup still require independent review and live negative tests.
- Package-store signing/attestation, licence/rights clearance, key rotation, revocation propagation, privacy/legal review, domain expert review and production operational ownership remain outstanding.

A successful CI run proves only the exact code and test environment in that run. It is not a production-readiness declaration, security certification, regulatory opinion, safety assurance or commercial-use permission.
