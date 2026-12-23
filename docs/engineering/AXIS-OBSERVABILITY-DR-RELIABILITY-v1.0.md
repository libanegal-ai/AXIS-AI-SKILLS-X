# AXIS Production Observability, Disaster Recovery & Reliability Engineering v1.0

**Document ID:** AXIS-ODRR-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Reference telemetry library, tests and operational runbooks; monitoring stack and DR drills not deployed.

## 1. Scope
Defines the operational baseline for PostgreSQL, NATS JetStream, outbox relays and secure workers. It does not claim live dashboards, paging, production SLO attainment, backups or completed recovery exercises.

## 2. Telemetry
The services/observability package provides execution counters, duration observations, Prometheus text exposition, W3C traceparent v00 parsing/formatting and a strict low-cardinality label allow-list. It rejects tenant, actor, request and asset identifiers as metric labels. This is not a full OpenTelemetry SDK or deployed backend. Production should export through an approved SDK and authenticated collector.

## 3. Required signals
- API/dispatcher: request rate, 4xx/5xx, authorization denials, dispatch latency.
- Outbox/broker: oldest pending age, unpublished count, relay failures, stream bytes/messages, consumer pending, redelivery and DLQ age.
- Workers: active count, execution duration, success/failure/deferred, lease expiry, retries and policy denials.
- PostgreSQL: availability, connection saturation, replication lag, transaction latency, deadlocks, storage, backup age and RLS denials.
- KMS/identity: signing/verification failures, throttling, key disablement and workload identity failures.
Never export payloads, secrets, tenant IDs, VINs, emails or arbitrary exception messages.

## 4. Proposed SLOs (targets, not measured)
| Indicator | Initial target | Measurement |
|---|---:|---|
| Dispatch API availability | 99.9% monthly | Successful eligible requests / eligible requests |
| Accepted job completion | 99.5% within 5 min | Completed jobs in window / accepted jobs |
| Queue age | 99% under 60 sec | Enqueue to first worker claim |
| Audit durability | 100% before acknowledgement | Acknowledged completions with durable audit |
| Recovery point objective | 5 min target | Measured data-loss window in drill |
| Recovery time objective | 60 min target | Measured restoration time in drill |
These objectives require owner approval, workload baselines and production measurement. No attainment is claimed.

## 5. Alert policy
- Critical: API unavailable, database primary unavailable, JetStream quorum unavailable, audit sink unavailable, KMS broadly failing.
- High: oldest outbox or queue age above 5 minutes, sustained DLQ growth, replication lag above 60 seconds, worker fleet unavailable.
- Warning: retry rate above 5% for 10 minutes, consumer pending rising, backup age beyond schedule, storage above 75%.
Alerts require severity, owner, environment, runbook and correlation reference. Tune thresholds after baselining.

## 6. Recovery runbooks
### PostgreSQL primary failure
Declare incident; freeze risky schema changes; verify provider failover and replica health; promote/route using approved provider procedure; reconnect with bounded backoff; validate RLS, migration version, audit continuity and job counts; reconcile outbox/inbox; replay idempotently; record measured RPO/RTO before resuming dispatch.
### NATS cluster failure
Throttle dispatch if durability/quorum is uncertain; inspect cluster and storage; restore quorum or recover approved replicated storage; verify durable consumers and retention; replay outbox with stable message IDs; validate idempotency and audit before reopening traffic.
### KMS outage or compromise
Fail closed; never fall back to local HMAC. For outage pause signing/processing and preserve queued work. For compromise disable/revoke key, quarantine messages signed by it, activate approved replacement and reconcile audit evidence.
### Backup restore
Restore encrypted backup/PITR to isolated environment; validate migration version, row counts, tenant boundaries and audit chain; reconcile broker/outbox/inbox; run smoke tests; record exact restore point and obtain recovery approval.

## 7. Backup and recovery controls
Define backup frequency, retention, encryption, access and legal hold per environment. Enable PostgreSQL PITR where supported and validate WAL continuity. Back up JetStream persistent storage using a tested supported method. Protect KMS key recovery/deletion separately. Run quarterly restore drills and retain immutable evidence including measured RPO/RTO.

## 8. Failure-injection matrix
Required non-production tests: PostgreSQL primary termination; NATS node/leader loss; duplicate outbox publish; worker termination before/after audit; lease expiry and stale acknowledgement; KMS throttle/timeout/disablement/rotation; audit database outage; storage pressure; network partition; backup restore with queued and in-flight jobs.
Expected invariants: no cross-tenant access; no acknowledgement before durable audit; no silent loss of accepted work; duplicates idempotent; untrusted envelopes fail closed; every recovery has measured RPO/RTO.

## 9. Release gates
1. Integrate OpenTelemetry SDK and authenticated collector.
2. Deploy metrics, dashboards, logs, traces and alert routing.
3. Approve SLO/SLI definitions from production baselines.
4. Enable encrypted backups/PITR and complete restore drill.
5. Complete PostgreSQL/NATS failover and failure-injection exercises.
6. Test KMS outage/rotation and incident response.
7. Complete independent security and operational readiness reviews.

## 10. Evidence discipline
Passing unit tests proves telemetry helper behavior only. SLOs are targets; runbooks are procedures, not completed drills. No live observability stack, alerting, backup, failover, RPO/RTO measurement or production reliability is claimed.
