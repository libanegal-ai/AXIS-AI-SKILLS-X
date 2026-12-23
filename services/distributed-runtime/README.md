# AXIS Distributed Execution Runtime v1.0

Broker-neutral reference contracts for signed execution envelopes, policy-gated dispatch, at-least-once worker processing, idempotency, bounded retries, dead-letter routing and audit-before-ack.

## Trust boundary

- The dispatcher receives authenticated tenant/actor context from trusted identity middleware and invokes the host authorization policy before enqueue.
- Workers verify an HMAC envelope signature, lifetime, environment, identifiers and Skill version syntax before execution.
- The worker's injected `execute` callback must call the AXIS Secure Runtime + secure gateway; never invoke Skill source directly in production.
- The queue, idempotency store and audit sink must be durable, tenant-aware host adapters. No broker or database SDK is bundled.
- Acknowledge only after successful execution, audit and idempotency completion. Delivery is at-least-once; handler side effects must be idempotent or transactionally coordinated.

## Operational model

Use transactional outbox at dispatch and consumer inbox/idempotency at worker. Use bounded visibility leases, exponential backoff with jitter, max attempts and tenant-isolated DLQs. This reference accepts a delay from the host; it does not itself calculate backoff or run a poll loop.

## Limitations

No live broker, PostgreSQL adapter, distributed lock, KMS/HSM, container runtime, network policy, metrics exporter or deployed worker is included. HMAC is a test/reference signer; production must use managed asymmetric workload identity or KMS signing and rotation. This package is not a sandbox or production-ready deployment.
