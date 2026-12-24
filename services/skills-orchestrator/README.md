# AXIS Skills Orchestrator v0.1.0

**Status:** Test-environment integration adapter; host adapters and live services are not provisioned here.

## Purpose

This service composes tenant-scoped Registry lookup, GCTI SkillPolicyEngine, atomic quota reservation, SkillExecutionEngine and durable evidence callbacks into one deny-by-default execution path. The Developer API can delegate to it by receiving an orchestrator instance in DeveloperAPIGateway.

## Mandatory sequence

1. Derive tenant and actor from the authenticated principal and verify its execution context.
2. Resolve the exact tenant-bound Skill ID/version and require approved_for_testing.
3. Derive requested scopes and data classifications from the trusted registry manifest.
4. Obtain a server-side cost estimate; callers cannot set their own trusted price.
5. Require GCTI policy allow bound to tenant, actor, Skill/version and canonical input digest.
6. Atomically reserve quota and a unique idempotency reservation before dispatch.
7. Require a durable recovery case against the reservation and original idempotency key. Every quota adapter must create it atomically with the reservation and return recovery_case_id. If that reference is missing, cancel the reservation and do not dispatch.
8. Persist pre-dispatch authorisation evidence. If this fails, cancel the reservation; the recovery worker later closes the case without runtime dispatch.
9. Call the existing Skills Execution Engine, which independently validates lifecycle, manifest, package digests, approval and external sandbox dispatch.
10. Settle quota and append outcome evidence. Settlement/evidence failures require reconciliation and must not be reported as a clean success.

## Host adapter contracts

- registry_get(tenant_id, skill_id, skill_version): authoritative tenant-bound immutable registry record.
- cost_estimator(...): server-side integer minor-unit estimate and currency.
- quota_reserve(...): atomically create the tenant budget/quota reservation and durable recovery case in one transaction, enforce a unique tenant + actor + idempotency key, and return reservation_id plus recovery_case_id. Never implement as read then write.
- quota_settle(...): idempotent settlement/cancellation tied to reservation ID and tenant.
- quota_reserve(...): must atomically create the quota reservation and recovery case and return both reservation_id and recovery_case_id.
- audit_append(event): durable append-only evidence store.
- clock(): trusted UTC Unix timestamp.
- policy_engine: existing SkillPolicyEngine.
- execution_engine: existing SkillExecutionEngine with trusted registry/package/sandbox adapters.

## Developer API integration

Pass the orchestrator instance to DeveloperAPIGateway(..., orchestrator=...). In that mode the gateway delegates execution to the orchestrator and bypasses its legacy direct SecureSkillRuntime handler route. The HTTP host must still authenticate tokens cryptographically, derive tenant identity from verified membership, enforce request limits, and bind persistent idempotency storage.

## Deliberate limits

- Execution is restricted to the test environment by the orchestrator and existing execution engine.
- This repository change does not provision a live PostgreSQL database, quota ledger, OIDC provider, evidence store, or OS/container sandbox.
- Atomicity and durability depend on host adapter implementations and require live database/concurrency tests.
- Unit tests use fakes and establish call ordering/fail-closed behavior only.
- No production readiness, commercial permission, legal compliance, safety certification or independent security assurance is claimed.

## Recovery safety

SkillOrchestrator requires a durable recovery case before dispatch. The PostgreSQL quota adapter returns that case atomically with the reservation.
Every host quota adapter must implement the same atomic reservation-plus-recovery
contract; no non-atomic fallback is accepted. The registry recovery module exposes
ExecutionRecoveryCoordinator.recover_pending(...) for scheduled workers.
The worker may inspect and reconcile an existing runtime operation by its original
idempotency key, but has no runtime execution capability. It only settles quota
from an authenticated, tenant/actor/key-bound runtime receipt. Unknown or
unverified outcomes are fenced for manual review. The host must supply durable
database adapters, a signature-verifying runtime inspector and a scheduler; these
are integration contracts, not deployed production services.