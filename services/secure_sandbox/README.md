# AXIS Secure Sandbox Broker v0.1.0

## Purpose
A fail-closed broker between Skills Runtime and an independently operated container/VM backend. It validates tenant/job identity, package and input boundaries, resource ceilings, network policy, idempotency, pre-dispatch audit, output size and cleanup confirmation.

## v0.1 controls
- Test environment only; production and staging are rejected.
- Tenant/actor UUID validation; tenant-scoped idempotency key.
- Package <= 50 MiB; JSON input <= 1 MiB; output <= configured 1 MiB.
- Timeout 1–300 seconds; memory 32–2048 MiB.
- Network egress disabled; any non-empty allowlist is rejected.
- Backend must return execution ID, container_or_vm profile and cleanup confirmation.
- Job store must atomically reserve the tenant/idempotency key and durably store outcomes.
- A durable start audit event is required before backend dispatch.

## Mandatory backend contract
backend.run(spec) must create a disposable isolated container or VM with separate tenant/job boundary, non-root identity, no privileged mode, no host mounts, read-only base filesystem, bounded ephemeral writable storage, CPU/memory/PID/time limits, syscall restrictions, network disabled, no inherited host secrets, bounded output, kill-on-timeout and verified cleanup. The backend must be independently hardened and reviewed. This broker does not implement OS isolation.

The job store must provide atomic concurrent reservation and durable get/complete. The audit adapter must durably persist before returning. Production adapters must reconcile uncertain backend outcomes and audit failures.

## Limitations
Fake backend and in-memory job store are used only in unit tests. No Docker/Podman/containerd/Firecracker/VM backend is included or configured. No live database, atomic durable reservation, OS sandbox, network namespace, seccomp/AppArmor, secrets manager, malware scan, penetration test, security review or deployment is claimed. Backend isolation/cleanup fields are adapter assertions, not cryptographic attestation.

Runtime must be explicitly wired to SecureSandboxBroker.execute. Do not execute untrusted Skills until a real hardened backend, durable job store and audit integration have been configured and reviewed.

Conformance workflow: .github/workflows/secure-sandbox-conformance.yml


## Durable Job Store & Recovery v0.1.0

Migration: `migrations/005_sandbox_jobs.sql`. Adapter:
`src/postgres_job_store.py` (`PostgresSandboxJobStore`).

- Tenant-scoped idempotency is enforced by a PostgreSQL unique constraint.
- `reserve` uses one atomic INSERT ... ON CONFLICT operation.
- Job result/status and audit are written through the same trusted tenant transaction adapter.
- `claim_stale` uses `FOR UPDATE SKIP LOCKED` and a time-bounded reconciliation lease.
- A stale `running` job becomes `reconciliation_required`; it is **never blindly re-executed**.
- A trusted recovery worker must query the backend by its execution ID/idempotency key and call `complete` only after an authoritative terminal outcome is known.

The migration requires the shared AXIS tenant function `axis_current_tenant_id()`. Deploy with a non-owner application role without BYPASSRLS and explicitly reviewed grants. Unit tests use fake cursor/transaction adapters; they do not prove PostgreSQL SQL behaviour, RLS enforcement, crash recovery against a real backend, or concurrent database correctness. No live migration or production database test is claimed.


## Sandbox Execution Reconciliation Service v0.1.0

Implementation: `src/sandbox_reconciler.py`; tests:
`tests/test_sandbox_reconciler.py`; workflow:
`.github/workflows/secure-sandbox-reconciliation.yml`.

The reconciler claims stale tenant-scoped jobs and calls only the backend
`lookup(tenant_id, idempotency_key, execution_id)` contract. It never calls
`run`, never resubmits a Skill, and never treats a missing backend record as
proof that execution did not happen. `running`, `not_found`, `unknown`, or
backend lookup errors remain unresolved for a later lease/reconciliation pass.
Terminal results are accepted only with matching execution identity, cleanup
confirmation, the required isolation profile, and bounded finite-JSON output.

A production backend must provide authoritative lookup semantics for both
execution ID and idempotency key, including the uncertain window where the
worker crashed after backend dispatch but before the execution ID was stored.
A backend that cannot provide this contract must leave the job unresolved and
must not be retried automatically. This service does not implement a real
backend, PostgreSQL deployment, scheduler, or distributed worker lease itself.
Unit tests use fake adapters and are not evidence of production recovery.


## Docker Sandbox Backend Adapter v0.1.0

Adapter: `src/docker_backend.py`; contract tests:
`tests/test_docker_backend.py`; workflow:
`.github/workflows/docker-sandbox-backend-conformance.yml`.

The adapter accepts an injected Docker SDK-compatible client and requires a
runner image pinned by SHA-256 digest. It creates a disposable container with
network disabled, read-only root, non-root UID/GID, all Linux capabilities
dropped, no-new-privileges, PID/memory/CPU limits, a bounded ephemeral tmpfs,
no host mounts and no environment secrets. Package and input are staged into
the ephemeral workspace before start. Stdout is treated as a bounded JSON
result; containers are forcibly removed and cleanup is only reported when
removal succeeds. Lookup is read-only and never starts a container.

The trusted runner image is a separate deliverable and must implement the
documented `/axis/runner --package ... --input ...` contract. The adapter
does not build or verify that image, inspect its provenance, install Docker,
configure daemon/rootless mode, supply a reviewed seccomp profile, or attest
kernel isolation. The Docker daemon and host remain part of the trusted
computing base. Fake SDK objects in unit tests do not prove real container
isolation, timeout behaviour, cleanup, network policy or resource enforcement.

Important integration limitation: the current broker/reconciler lifecycle must
retain authoritative backend execution metadata and cleanup evidence. A stopped
container found by lookup is not considered cleaned up; the reconciler therefore
leaves it unresolved until a trusted backend controller confirms cleanup.
Do not enable untrusted Skills or production workloads from these adapter tests.


## Trusted Runner Image v0.1.0

Source: `runner/` (Dockerfile, runner protocol, isolated worker and tests).
The runner accepts only the `python3-stdlib-v1` request/response contract,
checks Skill ID/version and package/input SHA-256 values supplied by the
authorised broker, validates archive paths and limits, and returns one bounded
JSON object. It does not install Skill dependencies or permit network access.

The base image is not selected implicitly. A release operator must provide a
reviewed Debian-based Python image pinned by immutable SHA-256 digest. Unit
tests run automatically; a real Docker build/smoke test is an explicit
workflow-dispatch operation requiring that reviewed digest. No image build,
container execution, registry push or production deployment is claimed until
that workflow has been run successfully.


## Durable Execution Controller Store v0.1.0

- Migration: `migrations/006_execution_controller.sql`.
- Adapter: `src/execution_controller.py`.
- Adds tenant-scoped transactional dispatch outbox and backend execution ledger.
- `reserve_and_enqueue` writes the job reservation, immutable execution binding, dispatch intent and pre-dispatch audit in one tenant transaction.
- Duplicate idempotency requests reuse the same job only when actor, Skill/version and package/input digests match; changed bindings are rejected.
- `claim_dispatch` uses `FOR UPDATE SKIP LOCKED` and a time-bounded lease.
- `record_backend_acceptance` persists the backend execution ID before dispatch acknowledgement.
- `acknowledge_dispatch` only marks an actively leased outbox item delivered.

This is the durable database/control-plane foundation, not a complete running worker controller. A trusted dispatcher, idempotent backend `create_or_get`, durable backend result store, live PostgreSQL/RLS tests, fault-injection tests and production security review remain required. The unit tests use fake transaction/cursor adapters.


## Trusted Execution Dispatcher & Persistent Backend Result Capture v0.1.0

- Dispatcher: `src/trusted_dispatcher.py`; tests: `tests/test_trusted_dispatcher.py`.
- `TrustedExecutionDispatcher.dispatch_once` claims tenant-scoped outbox events, calls backend `create_or_get`, persists the backend execution identity, then acknowledges the outbox lease.
- If the dispatcher crashes after backend acceptance but before acknowledgement, the lease may be retried. The backend MUST implement idempotent `create_or_get` keyed by tenant + AXIS job ID and return the same execution rather than launching a second Skill run.
- `capture_result` reads the authoritative backend result by tenant, job and execution ID, then persists status, bounded output JSON, SHA-256 and cleanup confirmation in the backend execution ledger. The backend result read must continue to work after the container is removed.
- Terminal results are accepted by the store only when cleanup is confirmed; a different result cannot overwrite an already recorded state.

**Important boundary:** this is the AXIS dispatcher and persistence adapter contract, not a concrete production Docker controller. The actual trusted backend must durably record dispatch intent before container creation, recover a container by immutable job labels after a controller crash, persist bounded output and terminal status before cleanup, and expose that record independently of container lifetime. A Docker daemon, live PostgreSQL, durable object store, encryption/key management, scheduler, rootless host configuration, seccomp/AppArmor profile and real crash/fault-injection environment are not configured or verified here. The backend adapter must not report `not_found` as proof that execution never occurred and must never create a second execution for the same tenant/job key.


## Trusted Docker Backend Controller Lifecycle Hooks v0.1.0

- Migration: `migrations/007_durable_backend_container_identity.sql` (after 006).
- Docker adapter: `src/docker_backend.py` now accepts an optional trusted execution recorder.
- PostgreSQL binding: `PostgresDockerExecutionRecorder` in `src/execution_controller.py`.
- The recorder stores the container identity immediately after Docker creates it and before the runner is started.
- On terminal execution, the adapter first stores a bounded result in `cleanup_pending`; it removes the container only after that durable write succeeds. After successful removal, it records the terminal state with cleanup confirmation.
- If durable result persistence fails, the adapter deliberately leaves the container in place and reports cleanup as unconfirmed so a trusted recovery process can inspect it. A missing/uncertain result is never treated as permission to re-execute.

**Still not production-ready:** these are lifecycle hooks and a PostgreSQL adapter contract, not a deployed controller daemon or configured backend service. The host must construct a recorder bound to the authenticated tenant/job/backend execution, provide package/input bytes through an authorised resolver, operate the Docker client only inside a dedicated trusted worker, and run a recovery loop that inspects preserved containers and durable records. Live PostgreSQL, actual Docker daemon, crash-at-each-boundary tests, durable output encryption/object storage, image provenance, rootless host and seccomp/AppArmor configuration remain unverified. Unit tests with fake Docker SDK objects do not prove OS isolation.


## Durable Trusted Docker Backend Worker v0.1.0

- Worker/controller: `src/durable_docker_controller.py`; tests: `tests/test_durable_docker_controller.py`.
- Worker lease migration: `migrations/008_backend_worker_leases.sql` (after 007).
- `create_or_get` derives a stable backend execution identity from tenant + job and records it before a worker is allowed to execute.
- `run_once` claims accepted backend work under a tenant-scoped lease, resolves the authorised package/input through an injected resolver, binds the Docker lifecycle recorder, and invokes the injected digest-pinned Docker backend.
- Docker container names are deterministic per tenant/idempotency key, providing a second duplicate-creation barrier if a worker crashes between Docker create and recording the container ID.
- Docker lifecycle callbacks persist container identity before runner start, persist bounded output in `cleanup_pending` before container removal, then record terminal state only after cleanup succeeds.
- The controller's `get_result` reads the durable PostgreSQL backend ledger, not Docker's container list.

**Critical limitations:** no production worker process, scheduler, PostgreSQL deployment, Docker daemon or authorised package resolver is configured. The resolver must verify tenant, actor, Skill version, package/input digests and rights before returning bytes. The small crash window between Docker container creation and persisting its ID still requires host-side reconciliation by deterministic container name/labels; a duplicate-name conflict must remain unresolved, never launch a second container. Live PostgreSQL/RLS, actual Docker crash recovery, real container isolation and independent security review remain open.
