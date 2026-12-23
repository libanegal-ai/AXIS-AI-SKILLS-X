# AXIS Distributed Execution Runtime v1.0

Broker-neutral reference contracts for signed execution envelopes, policy-gated dispatch, transactional outbox adapter requirements, at-least-once worker processing, tenant-scoped idempotency, bounded retries, dead-letter routing and audit-before-ack.

## Trust boundary

- The dispatcher receives authenticated tenant/actor context from trusted identity middleware and invokes host authorization before enqueue.
- The durable queue adapter must implement `publish_with_outbox` atomically: persist job and `execution.requested` outbox event in one transaction.
- Workers verify envelope HMAC, lifetime, environment, identifiers and Skill version before execution.
- The worker's injected `execute` callback must call AXIS Secure Runtime + secure gateway; never invoke Skill source directly.
- Queue, idempotency and audit adapters must be durable and tenant-aware.
- Acknowledge only after successful execution, durable audit and idempotency completion. Delivery is at-least-once; side effects must be idempotent or transactionally coordinated.

## Operational model

Host adapters and supervisors must implement bounded visibility leases, lease renewal/fencing, exponential backoff with jitter, max attempts, tenant-isolated DLQs, cancellation and graceful shutdown. The reference processor does not implement a polling loop or scheduler.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py' -v
```

## Limitations

No live broker, PostgreSQL adapter, KMS/HSM, container runtime, network policy enforcement, metrics exporter or deployed worker is included. HMAC is a test/reference signer; production must use managed asymmetric workload identity and key rotation. Kubernetes manifests are templates. This package is not a sandbox or production-ready deployment.
