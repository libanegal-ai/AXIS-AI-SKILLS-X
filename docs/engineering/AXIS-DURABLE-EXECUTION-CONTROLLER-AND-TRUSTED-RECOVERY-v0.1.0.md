# AXIS Durable Execution Controller & Trusted Backend Recovery v0.1.0

**Status:** Proposed implementation specification and engineering work package — not implemented or production approved  
**Scope:** Durable control plane for AXIS Skill execution across policy, runtime, sandbox broker, backend, job ledger and reconciliation.

## 1. Problem statement

The current broker reserves a durable job before dispatch, but the Docker backend creates and later removes a container within one call. If the broker/worker crashes after dispatch or after the container is removed but before the terminal result is committed, the database can remain `running` or `reconciliation_required` while Docker lookup returns `not_found`. A missing container is not proof that the Skill never executed or failed. Automatic replay could duplicate side effects.

The controller must preserve execution identity and result independently of the disposable container lifecycle.

## 2. Target architecture

1. **Execution API:** accepts only a policy-approved, tenant-bound execution request with exact Skill version, package digest, input digest and idempotency key.
2. **Durable job ledger:** atomically reserves tenant + idempotency key and records actor, Skill identity, input/package digests, policy decision reference and lifecycle.
3. **Controller queue/outbox:** writes a dispatch intent in the same database transaction as job reservation. A dispatcher claims it with a lease; no direct untracked dispatch.
4. **Trusted worker controller:** creates a backend execution record before starting the sandbox. The record is keyed by immutable job ID and idempotency key.
5. **Sandbox executor:** runs the disposable container/VM and streams bounded status/result to the trusted controller, not directly to the public API.
6. **Result ledger:** commits the authoritative terminal result, output digest, backend execution ID and cleanup status before acknowledging completion.
7. **Reconciler:** queries controller-owned durable execution records; never infers terminal failure from a missing container and never blindly replays.
8. **Transactional audit/outbox:** records pre-dispatch, dispatch, state transitions, completion, failure, timeout, cleanup and reconciliation events.

## 3. Required state machine

- `reserved`: idempotency key reserved; no dispatch intent yet.
- `queued`: durable dispatch intent committed.
- `dispatching`: controller owns a time-bounded dispatch lease.
- `accepted`: backend execution record exists and is queryable.
- `running`: backend confirms active execution.
- `succeeded`: terminal output and digest durably committed.
- `failed`: authoritative terminal failure committed.
- `timed_out`: authoritative timeout/termination confirmed.
- `cleanup_pending`: execution ended but resource cleanup is unconfirmed.
- `reconciliation_required`: state uncertain; no replay allowed.
- `cancel_requested`: cancellation requested, not yet confirmed.
- `cancelled`: backend confirms execution stopped and cleanup is confirmed.

State transitions must be monotonic and validated by the controller. Terminal states cannot be rewritten except through a separately audited correction record.

## 4. Idempotency and dispatch semantics

- Unique key: tenant ID + caller idempotency key.
- Bind the reservation to actor, Skill ID/version, package SHA-256, canonical input SHA-256 and policy decision.
- Reusing the key with any different binding returns a conflict; it must not dispatch.
- Outbox dispatch is at-least-once delivery, but backend acceptance must be idempotent by immutable job ID.
- The controller must create or retrieve the same backend execution record on duplicate dispatch messages.
- Never claim exactly-once execution. The target is at-most-one accepted execution per job identity, with durable result recovery.
- Quota/budget reservation must be atomic with job reservation or use a durable reservation ledger; settle only from authoritative terminal outcomes.

## 5. Backend contract

The trusted backend controller must expose authenticated, tenant/job-bound operations:

- `create_or_get(job_id, idempotency_key, immutable_execution_spec)`
- `get(job_id, backend_execution_id)`
- `cancel(job_id, backend_execution_id)`
- `get_result(job_id, backend_execution_id)`
- `confirm_cleanup(job_id, backend_execution_id)`

Every response must bind to the exact job ID, tenant ID, Skill ID/version and package/input digests. The backend record and result must survive container deletion, worker process restart and container host restart within the defined recovery objective.

The Docker container remains a disposable execution boundary; it is not the system of record.

## 6. Security requirements

- Only a dedicated controller service can access the Docker/VM control plane.
- The API, Skills and general application services never receive daemon socket access.
- Mutual authentication between controller, worker and ledger; short-lived scoped credentials.
- No tenant secrets or host credentials are passed to Skills.
- Network egress denied at host/network policy as well as container configuration.
- Signed, digest-pinned runner image with verified provenance and SBOM.
- Strict resource quotas, bounded queue depth, per-tenant concurrency and rate limits.
- Validate all backend callback/result identity and digest fields; reject mismatches.
- Pre-dispatch audit must commit before execution side effects; completion and audit use one transaction or transactional outbox.
- Output schema validation and output-size/depth limits before result publication.

## 7. Crash and fault-injection matrix

| Failure point | Required recovery |
|---|---|
| Before job/outbox commit | No job dispatch; client may retry same request |
| After reservation, before dispatch | Outbox dispatcher claims queued job |
| During create_or_get | Query by job ID; do not create a second execution |
| After backend accepts, before DB acknowledgement | Query durable backend record by job ID and reconcile |
| Worker dies while Skill runs | Backend retains status; controller resumes observation |
| Container exits, result not yet persisted | Result remains retrievable from durable backend result store |
| Container removed, cleanup confirmation lost | Backend controller retains cleanup record; reconcile without rerun |
| Database or audit temporarily unavailable | Outbox/ledger retry; no untracked execution or false terminal status |
| Cancellation races with completion | Serialize state transition; report confirmed outcome |
| Duplicate queue delivery | Backend create_or_get returns same execution record |

## 8. Implementation sequence

1. Add migration for dispatch outbox and immutable execution records.
2. Implement tenant-scoped PostgreSQL repositories and transaction-bound audit/outbox.
3. Implement controller state machine and conflict-safe idempotency.
4. Implement authenticated backend controller with durable result storage independent of containers.
5. Adapt Docker backend to report status/result to controller and separate cleanup from result persistence.
6. Implement dispatcher, lease renewal, cancellation and reconciliation worker.
7. Add live PostgreSQL concurrency/RLS tests and fault-injection integration tests.
8. Run real container tests on a dedicated hardened worker host.
9. Complete security review before considering any production release.

## 9. Acceptance criteria

- Duplicate requests with same tenant/key and same immutable binding return the same job.
- Same key with changed actor, Skill version, package digest, input digest or policy binding is rejected.
- A crash at every row in the fault matrix is recoverable without blind replay.
- Backend result remains retrievable after container deletion.
- Unknown/not-found backend status never becomes a fabricated failure.
- Audit and dispatch intent cannot diverge silently.
- Cross-tenant job lookup and result access fail closed.
- Concurrent quota reservations cannot exceed configured limits.
- Real Docker/VM isolation, network denial, resource enforcement and cleanup are independently verified.
- All terminal state changes are auditable and immutable.

## 10. Explicit non-claims

This document does not represent implementation, live PostgreSQL verification, real backend deployment, exactly-once execution, container escape resistance, penetration testing, certification or production approval. Keep execution restricted to test environments until P0 sandbox security gates are closed.
