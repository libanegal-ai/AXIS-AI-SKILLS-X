# AXIS Live PostgreSQL & NATS JetStream Execution Integration v1.0

**Document ID:** AXIS-LIVE-EXEC-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Live PostgreSQL + NATS JetStream integration tests passed in CI; production deployment not approved

## 1. Objective

Connect the existing AXIS signed execution envelope, Secure Runtime and worker processing model to a real PostgreSQL database and a real NATS JetStream message broker. PostgreSQL provides durable tenant-scoped execution state, idempotency, audit and transactional outbox. NATS JetStream provides durable broker delivery and pull-based worker distribution.

## 2. Live topology

`Trusted API / Dispatcher → PostgreSQL transaction (job + outbox) → Outbox Relay → NATS JetStream durable stream → Pull Consumer → signed-envelope validation → PostgreSQL lease + inbox/idempotency → Secure Runtime execution callback → PostgreSQL audit + completion → NATS ACK`

A failed execution is recorded in PostgreSQL, its attempt is closed, and a new signed message envelope with a new message ID is inserted into the outbox with a delayed availability time. The original JetStream delivery is acknowledged only after retry state and its next outbox event have committed.

## 3. PostgreSQL

- Migration order: identity 001, identity 002, signed context 003, execution 001, execution 002.
- The runtime role must be non-owner and `NOBYPASSRLS`. Tenant/actor GUCs are signed per transaction with a host-provisioned 256-bit+ context key; database RLS helper functions verify the HMAC against a protected key registry. Unsigned or manually spoofed GUCs resolve to NULL and fail closed. The runtime role receives no SELECT access to the signing-key table.
- Job, outbox, inbox, attempt and dead-letter records are tenant-scoped.
- Composite tenant/job foreign keys prevent cross-tenant references.
- Transactional dispatch writes the job and outbox event in one transaction.
- Outbox relay claims are leased using `FOR UPDATE SKIP LOCKED`.
- Consumer idempotency is durable and tenant-scoped.
- Attempt evidence is append-only; audit records use the identity migration's per-tenant hash-chain trigger and an idempotent event key.
- Each adapter instance is bound to one tenant and actor. Workers should instantiate adapters only after verifying the signed envelope.

## 4. NATS JetStream

- Stream: `AXIS_EXECUTIONS`.
- Subject: `axis.execution.v1`.
- Storage: JetStream file-backed stream with work-queue retention.
- Relay uses `Nats-Msg-Id` for broker deduplication where supported by the server's duplicate window.
- Consumer uses a durable pull subscription.
- PostgreSQL remains the system of record; JetStream delivery is at-least-once.
- The outbox relay is tenant-bound; run a trusted relay instance for each tenant or a reviewed scheduler that enumerates active tenants.
- Retry creates a new message ID and a new signed envelope, preventing broker deduplication from suppressing a later attempt.

## 5. Worker trust boundary

The consumer validates envelope signature, lifetime, environment and identity syntax before creating tenant-bound DB adapters. The injected `execute` callback must call AXIS Secure Runtime and the secure E2E gateway. It must not invoke Skill source directly. The CI demo callback is synthetic and is not a deployed Skills executor.

## 6. Tests and evidence

<badge>CI passed: 18/18 jobs</badge>

GitHub Actions run `51240888297` completed successfully at commit `4b687eed0a210f19c93f632b9b3aaf945cc123f0`: all **18/18 jobs passed**. The live infrastructure job applied all five migrations against PostgreSQL 16, provisioned NATS JetStream, and used a non-owner, `NOBYPASSRLS` runtime role with signed tenant context.

- PostgreSQL live integration: **7/7 tests passed**, including tenant RLS, forged/unsigned GUC rejection, signed context acceptance, transactional outbox, idempotency, retry and hash-chain replay.
- NATS JetStream live integration: **2/2 tests passed**, including PostgreSQL outbox → JetStream → durable consumer → PostgreSQL worker completion and retry republishing.
- Distributed runtime conformance job: **41 tests passed**, with 9 external-service tests skipped in that isolated job because the live-service tests run separately.
- Full workflow: **18/18 jobs successful**.

Run: https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51240888297

Live tests cover:
- PostgreSQL job + outbox atomic transaction and duplicate idempotency rollback.
- Real RLS isolation between two tenant contexts, including audit-chain heads.
- Unsigned custom-GUC spoofing is rejected by signed transaction-context verification.
- Durable audit chain insertion and event replay idempotency.
- Worker completion and acknowledgement state.
- Retry attempt increment, re-signing and delayed outbox event.
- Real PostgreSQL outbox → NATS JetStream → consumer → PostgreSQL worker completion.

A successful CI run proves the tested schema and adapters against ephemeral CI services only. It does not prove deployment in the user's environment, production scale, HA/failover, backups, disaster recovery, KMS/HSM signing, real identity-provider integration, container isolation, or independent security assurance.

## 7. Dependencies and rights

Pinned test/integration dependencies:
- `pg8000==1.31.8` — BSD 3-Clause.
- `nats-py==2.17.0` — Apache-2.0.

Licence metadata and notices are recorded in `services/distributed-runtime/THIRD_PARTY_NOTICES.md`. Transitive dependency inventory, package hashes, SBOM and vulnerability review remain release gates.

## 8. Production gates

1. Replace reference HMAC signer with KMS/HSM-backed workload signing and rotation.
2. Configure NATS authentication, TLS/mTLS, account/subject permissions, stream limits, replication and durable storage.
3. Deploy PostgreSQL with encrypted storage, PITR backups, HA, least-privilege roles and tested RLS.
4. Run outbox relays and workers under process/container isolation, non-root and default-deny egress.
5. Implement tenant scheduler, quotas, backpressure, poison-message operations and queue-age/consumer-lag alarms.
6. Validate replay, worker crash, lease expiry, broker outage, DB outage, failover and restore.
7. Connect real verified OIDC claims and the Secure Runtime gateway.
8. Complete independent security review, dependency/SBOM review and Skill commercial-rights clearance.

This document records an engineering integration prototype, not a production release, certification or security assurance report.
