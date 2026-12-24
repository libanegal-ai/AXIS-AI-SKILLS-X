# AXIS Execution Recovery & Reconciliation Runbook v1.0

**Status:** Proposed operational procedure — requires security, SRE and product-owner review  
**Scope:** AXIS Skills quota reservations and uncertain runtime outcomes  
**Applies after:** registry migrations 004, 005 and 006 are reviewed and applied

## 1. Purpose and safety invariants

This runbook governs recovery when a Skill dispatch may have occurred but the caller did not receive a trustworthy result, or when quota settlement/evidence persistence failed.

The recovery worker is a reconciliation process, not an execution service. It MUST NOT dispatch, retry, replay or re-run a Skill. It may only inspect an existing runtime operation using the original tenant, actor and idempotency key.

Required invariants:

1. A quota reservation and its recovery case are committed in one PostgreSQL transaction.
2. No runtime dispatch occurs unless a durable recovery case exists.
3. One active lease may reconcile a recovery case at a time.
4. Only a receipt verified by the trusted runtime-inspection adapter and bound to tenant, actor and idempotency key may settle quota.
5. Unknown, missing, malformed, mismatched or unverifiable receipts move to manual review; they are not treated as success or failure.
6. A stale worker cannot finalize after its lease expires or ownership changes.
7. The recovery database role is separate from ordinary application credentials.
8. Recovery events are append-only and tenant/actor scoped by forced RLS.
9. Eight lease claims are the automatic retry ceiling; crashes leave an expiring lease for a later claim, and further attempts require manual review.
10. No operator action may cause a second runtime dispatch under the original idempotency key.

## 2. Database roles and migration order

Pre-provision the following roles as NOLOGIN, NOSUPERUSER and NOBYPASSRLS:

- axis_skills_owner — owns SECURITY DEFINER governance functions; no application login.
- axis_skills_recovery_worker — dedicated least-privilege recovery worker role; no application login.
- axis_skills_app — normal Skills application role.
- axis_gcti_writer — separately controlled policy-decision writer.

Apply migrations in order:

1. 004_skill_registry.sql
2. 005_gcti_quota_evidence.sql
3. 006_execution_recovery.sql

Review grants and function ownership in the target environment before deployment. Do not grant recovery claim/finalize execution to axis_skills_app, public, or general developer credentials. The worker must receive a trusted, signed tenant+actor transaction context; the CI GUC shim is not a production identity mechanism.

## 3. Worker composition

The host must provide:

- PostgresSkillsGovernanceStore with transaction_for_identity, policy_transaction_for_identity and a mandatory dedicated recovery_transaction_for_identity adapter.
- ExecutionRecoveryCoordinator with a unique worker UUID.
- A runtime_inspector.lookup adapter that queries the runtime's existing operation by tenant, actor and idempotency key.
- `RS256JWKSVerifier` from `services/identity/src/jwks_verifier.py`, configured with the runtime issuer's HTTPS JWKS URI and a bounded HTTPS fetch adapter.
- `SignedRuntimeReceiptInspector` from `services/skills_registry/src/runtime_receipts.py`, configured with the expected issuer/audience and a read-only GET transport for the original operation. It validates signature-verifier output, issuer, audience, `iat`/`exp`, token type, tenant, actor, idempotency key, execution identifier, status, cost and result digest; it returns only allow-listed claims.
- `RecoveryWorkerService` from `services/skills_registry/src/recovery_worker_service.py`, driven by a trusted control-plane identity source that yields tenant/actor pairs; the service caps batch sizes and exposes metrics without payloads.
- A scheduler/worker supervisor, bounded concurrency, metrics and alert delivery.

The coordinator deliberately exposes no execute or dispatch method. Do not implement a lookup adapter by calling the runtime execute endpoint. Do not trust a boolean supplied by an untrusted runtime response; verified=true must only be produced after cryptographic and request-binding verification in the trusted host adapter.

## 4. Scheduling and lease policy

- Start with a configurable periodic poll (for example, every 60 seconds), at most 50 tenant/actor identities per run and at most 25 cases per identity; validate the real workload before tuning.
- Use a distinct UUID per worker process and a lease duration within the database-enforced 5–900 second range.
- Keep runtime lookup timeouts comfortably below the lease duration.
- Use bounded concurrency and database connection-pool limits; do not start an unbounded worker per pending row.
- Pending and expired-lease cases may be claimed. Active leases return busy. Settled and needs_review cases are not automatically claimed.
- If a worker crashes, the lease expires and another worker may inspect the same existing operation. It must never dispatch it again.
- After eight expired/crashed lease attempts, the database moves the case to needs_review and stops automatic attempts.

The sample polling interval is an operational starting point, not a measured SLO or production performance guarantee.

## 5. Outcome handling

| Runtime inspection result | Required action |
|---|---|
| Verified succeeded receipt | Validate binding and fields; settle quota as settled if actual cost is within estimate |
| Verified failed receipt | Validate binding and fields; settle quota as failed if actual cost is within estimate |
| No receipt, timeout, unavailable inspector | Mark needs_review; retain reservation; do not charge or redispatch |
| Invalid signature, revoked key, wrong tenant/actor/key | Mark needs_review; retain reservation; raise security alert |
| Malformed status, digest, execution ID or cost | Mark needs_review; retain reservation |
| Actual cost exceeds estimate | Mark needs_review; do not silently increase quota |
| Lease lost or expired | Do not finalize; allow a later lease holder to reconcile |
| Settlement database failure | Leave case recoverable; lease expiry and later verified lookup may reconcile |

The database settlement function enforces that actual cost cannot exceed the reserved estimate. Additional charging requires a separately authorised commercial reconciliation workflow and must not be improvised by the worker.

## 6. Manual-review queue and operator procedure

Use the read-only recovery_review_queue(tenant_id, actor_id, limit) adapter under the dedicated worker context to inspect needs_review cases. The queue is tenant- and actor-scoped.

For each case:

1. Confirm the tenant and actor from the trusted identity context.
2. Inspect the immutable recovery event history and the quota reservation ledger.
3. Query the runtime through the approved read-only inspection path.
4. Verify the receipt signature and key status independently where required.
5. Compare tenant, actor, idempotency key, execution ID, terminal status, result digest and actual cost.
6. If evidence is incomplete or contradictory, keep the case in needs_review and escalate to the designated security/SRE owner.
7. Never manually change a reservation to settled based only on logs, a client assertion or an unverified response.
8. Never re-run the Skill to “see if it works”. Any separately authorised new business operation must use a new approved request and a new idempotency key, and must be handled outside this recovery process.

Migration 006 intentionally does not provide a generic manual override that can charge or settle an uncertain execution. Any future resolution workflow must be separately designed with dual control, immutable decision evidence, reason codes and explicit financial authority.

## 7. Monitoring and alerts

At minimum, export metrics without payloads or secrets:

- pending recovery case count and oldest pending age
- active lease count and expired lease count
- recovery attempts and attempt-limit transitions
- needs_review count and age
- runtime inspector latency, timeout and signature-verification failures
- lease_lost outcomes
- quota settlement failures and actual-cost-over-estimate events
- worker database connection failures and pool saturation

Alert on sustained growth in pending/needs_review cases, any receipt-binding or signature failure, attempt-limit transition, settlement failure, or unexpected recovery privilege use. Logs must not contain access tokens, private keys, raw sensitive payloads or complete runtime receipts.

Retention, alert thresholds, on-call ownership and recovery SLOs must be set by the deploying organisation after threat modelling and workload measurement.

## 8. Rollback and incident containment

- Stop/suspend the recovery scheduler if receipt verification, identity binding or database role integrity is in doubt.
- Do not drop recovery tables or clear leases to “unblock” work.
- Preserve immutable event evidence and database audit logs.
- Revoke or rotate compromised runtime receipt-verification keys through the approved key-management process.
- Revoke the dedicated worker credential/permission if misuse is suspected.
- Restore service only after incident owner approval and verification that no duplicate dispatch path exists.

## 9. Validation status and production gates

The repository contains implementation contracts, unit tests and CI-oriented PostgreSQL integration coverage for atomic recovery registration, quota settlement, leases, actor/tenant RLS, append-only events, unknown outcomes and bounded retry fencing. The signed receipt inspector has dedicated tests for issuer/audience/time/claim binding, malformed receipts and fail-closed verifier errors. The bounded worker loop has tests for trusted identity batches, duplicate identities and batch limits.

This document does not claim a deployed worker, production scheduler, real runtime receipt-signature integration, cloud KMS/HSM integration, production signed-context wiring, operational SLO, independent security review, penetration test, financial audit or production certification.

Before production enablement, require:

- reviewed and applied migrations in a production-like environment
- production OIDC/signed tenant context and KMS/HSM-backed key verification
- separate reviewed database roles and grants
- authenticated read-only runtime receipt lookup with cryptographic verification
- scheduler, monitoring, alerting, on-call and incident procedures
- load, failover, pool-exhaustion and lease-expiry tests at expected traffic
- security review and explicit product/finance approval
