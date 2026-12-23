# AXIS Distributed Execution Runtime v1.1

This service contains the signed execution envelope, policy-gated dispatcher, PostgreSQL persistence adapters, transactional outbox relay, NATS JetStream worker consumer and a PostgreSQL-only queue fallback.

## Live topology

`dispatcher → PostgreSQL job + outbox transaction → outbox relay → NATS JetStream → durable pull consumer → signature validation → PostgreSQL tenant lease/inbox → Secure Runtime callback → audit + completion → NATS ACK`

## Migrations

Apply in this order:
1. `services/identity/migrations/001_initial_identity_registry.sql`
2. `services/identity/migrations/002_rls_and_durable_audit.sql`
3. `services/identity/migrations/003_signed_tenant_context.sql`
4. `services/distributed-runtime/migrations/001_execution_queue.sql`
5. `services/distributed-runtime/migrations/002_postgres-live-adapter.sql`

Run migrations with a migration owner. Runtime DB role must be non-owner and `NOBYPASSRLS`. Each adapter instance is bound to one tenant and actor and signs transaction-local context with a host-provisioned 256-bit+ context key. RLS functions verify that signature against a protected database key registry; unsigned or spoofed custom GUC values fail closed. Never grant the runtime role SELECT on the key registry. Only create tenant-bound adapters after validating the signed execution envelope.

## NATS JetStream

- Stream: `AXIS_EXECUTIONS`
- Subject: `axis.execution.v1`
- Durable pull consumer.
- PostgreSQL transactional outbox relay publishes the signed envelope and marks the event published only after JetStream acknowledgement.
- Retry commits a new signed envelope, new message ID and delayed outbox event before the original broker message is acknowledged.

## Live test setup

```bash
python -m pip install -r requirements-live.txt
PYTHONPATH=src python -m unittest discover -s tests -p 'test_postgres_adapter.py' -v
PYTHONPATH=src python -m unittest discover -s tests -p 'test_nats_jetstream.py' -v
```

Tests require a PostgreSQL 16 instance with both identity migrations and both execution migrations applied, a non-owner `NOBYPASSRLS` runtime role, two synthetic tenants/accounts, and a NATS server started with JetStream enabled. GitHub Actions provisions these services for CI.

## Security boundary

The NATS worker verifies the signed envelope before creating tenant-bound database adapters. The injected `execute` callback must invoke AXIS Secure Runtime and secure E2E gateway. Never directly load Skill source in the worker.

## Limitations

HMAC is a reference/test signer, not production key management. CI service containers are ephemeral. No production cluster, managed database, replicated NATS cluster, KMS/HSM, real OIDC provider, process sandbox, production monitoring or independent security review is included. Delivery is at-least-once, not exactly-once. See `docs/production-profile.md` and the engineering integration paper for required gates.
