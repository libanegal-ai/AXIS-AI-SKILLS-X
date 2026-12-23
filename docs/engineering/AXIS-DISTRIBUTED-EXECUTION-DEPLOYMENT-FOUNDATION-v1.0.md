# AXIS Distributed Execution Infrastructure & Production Deployment Foundation v1.0

**Document ID:** AXIS-DEPF-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** PostgreSQL + NATS JetStream live integration prototype; CI passed 18/18 jobs; production deployment not approved

## 1. Objective

Extend the AXIS Foundational 10 and Secure Runtime foundations with broker-neutral distributed execution contracts: policy-gated dispatch, signed execution envelopes, durable queue adapter requirements, at-least-once processing, tenant-scoped idempotency, bounded retry/DLQ handling, audit-before-ack, PostgreSQL persistence schema and hardened worker deployment profiles.

## 2. Execution architecture

`Authenticated API → OIDC/tenant authorization → ExecutionDispatcher → transactional job + outbox → broker → worker → signed-envelope verification → idempotency/inbox → Secure Runtime gateway → durable audit → idempotency completion → broker acknowledgement`

The worker's injected execution callback must call the existing Secure Runtime and secure gateway. It must not import or execute Skill source directly.

## 3. Message and trust contract

The signed envelope binds message, tenant, actor, request, correlation, Skill ID/version, environment, issue/expiry times, attempt, idempotency key and payload. The worker validates signature, lifetime, identifier formats, environment and Skill version syntax. HMAC is included for tests/reference only; production requires managed KMS/HSM-backed workload signing, key rotation and authenticated service identity.

## 4. Delivery and consistency

Delivery is **at least once**, not exactly once. The durable queue adapter must implement `publish_with_outbox` by committing the execution job and `execution.requested` outbox event in one database transaction. The outbox relay publishes after commit. Consumer inbox/idempotency state must be durable and tenant-scoped.

The worker acknowledges only after execution, success audit and idempotency completion. Failures retry within a bounded attempt policy; poison/invalid messages go to a tenant-scoped DLQ. Production adapters must implement lease expiry, lease renewal, worker fencing, exponential backoff with jitter, cancellation and safe replay. The reference processor currently exposes retry/ack/DLQ interfaces but does not implement a broker poll loop, leases, heartbeat, fencing or retry scheduler.

## 5. PostgreSQL persistence

`services/distributed-runtime/migrations/001_execution_queue.sql` defines jobs, transactional outbox, inbox/idempotency, attempts and dead letters. Tenant RLS is enabled and forced for each table; attempts and dead-letter evidence are append-only. The migration is a proposed schema. Static tests do not prove PostgreSQL syntax, grants, transaction isolation or actual RLS enforcement. Run it against a disposable PostgreSQL instance using the intended non-owner, non-BYPASSRLS application roles before relying on it.

## 6. Deployment profile

Kubernetes templates under `deploy/kubernetes/` specify non-root execution, read-only root filesystem, RuntimeDefault seccomp, dropped capabilities, no privilege escalation, no service-account token, bounded resources and default-deny network policy with narrowly selected broker/database egress. They contain placeholder image, namespace, secrets, selectors and ports; they are not directly deployable.

## 7. Files

- `services/distributed-runtime/src/contracts.py`
- `services/distributed-runtime/src/envelope.py`
- `services/distributed-runtime/src/dispatcher.py`
- `services/distributed-runtime/src/worker.py`
- `services/distributed-runtime/tests/test_distributed_runtime.py`
- `services/distributed-runtime/tests/test_migration_contract.py`
- `services/distributed-runtime/migrations/001_execution_queue.sql`
- `services/distributed-runtime/docs/production-profile.md`
- `deploy/kubernetes/worker-deployment.template.yaml`
- `deploy/kubernetes/worker-network-policy.template.yaml`

## 8. Required production gates

1. Select broker and implement durable transactional outbox/inbox adapters.
2. Execute PostgreSQL migration and RLS adversarial tests with real application roles.
3. Implement lease claim/renewal, fencing, graceful shutdown, cancellation and retry scheduling.
4. Integrate KMS/HSM workload identity, signing-key rotation and broker mTLS.
5. Build and scan a minimal worker image; pin image by digest and verify provenance/SBOM.
6. Integrate real Secure Runtime gateway; test process/container isolation and network egress with a production-equivalent CNI.
7. Add tenant quotas, rate limits, queue-age/lag metrics, DLQ operations and incident runbooks.
8. Conduct load, failure-injection, replay, disaster-recovery and independent security tests.
9. Clear Skill commercial permissions and lifecycle release gates.

PostgreSQL 16 and NATS JetStream adapters are now exercised against ephemeral CI services; see [AXIS-LIVE-EXEC-001](AXIS-LIVE-POSTGRES-NATS-EXECUTION-INTEGRATION-v1.0.md). This is not deployment into the user's infrastructure. KMS/HSM, replicated production broker, managed database, container cluster, CNI enforcement, production image, identity-provider integration and independent security assurance remain open. Passing CI validates only the tested prototype.


## 9. Automated validation evidence

GitHub Actions run `51238703172` completed successfully at commit `c83c91f797dc0639486c0d82afb74b75cefa8005` with **17/17 jobs successful** across the full AXIS Foundational 10 conformance workflow.

The dedicated distributed-runtime job executed **25 tests**: 18 dispatcher/envelope/worker behavioural tests and 7 static PostgreSQL migration contract tests. Coverage includes policy denial before enqueue, transactional outbox adapter contract, TTL boundaries, envelope tampering/signature/expiry, tenant-bound idempotency, duplicate delivery, audit-before-ack, retry and DLQ paths, and RLS/append-only migration clauses.

Run: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51238703172

These tests use in-memory test doubles and static SQL inspection. They do not execute PostgreSQL migration, connect to a broker, prove transactional outbox atomicity, establish live tenant isolation, run a container sandbox or deploy a worker cluster.
