# AXIS Distributed Worker Production Profile (Proposed)

## Workload boundary

Run each worker in a separate container/pod under a non-root UID, read-only root filesystem, RuntimeDefault seccomp, no privilege escalation, no Linux capabilities, no service-account token, bounded CPU/memory and a small writable temporary volume. Do not mount host paths, Docker sockets, cloud instance credentials or developer credentials.

## Network boundary

Apply default-deny ingress and egress. Permit only authenticated NATS JetStream and required PostgreSQL/audit endpoints. Prefer a broker-only worker with all durable state mediated by trusted services; if direct database access is required, restrict it to the minimum schema and operations. NetworkPolicy is only effective with a supporting CNI and does not replace mTLS, workload identity or egress firewall controls.

## Messaging and reliability

The reference integration now includes a real NATS JetStream relay/consumer and PostgreSQL-backed transactional outbox/inbox adapters, exercised in ephemeral CI services. Production must configure NATS TLS/mTLS, authentication, account and subject permissions, file-backed replicated stream storage, retention/size limits, durable consumers, explicit acknowledgement, bounded redelivery and operational DLQ procedures.

Use a visibility lease longer than the enforced execution deadline, heartbeat/lease renewal, bounded concurrency, exponential backoff with jitter, tenant quotas, queue-age and consumer-lag alarms, and graceful shutdown. The current reference worker does not implement a continuous supervisor, heartbeat/lease renewal during long execution, cancellation or a tenant enumeration scheduler. It is a one-message pull-consumer component.

## Secrets and signing

Inject short-lived credentials through a managed secret provider or workload identity. Never put secrets in image layers, source control, environment dumps, logs or Skill payloads. Rotate NATS credentials and signing keys. HMACEnvelopeSigner is a test/reference signer; use KMS/HSM-backed asymmetric workload signing in production.

## Database

Apply migrations with a dedicated migration owner. Application roles must be non-owner and NOBYPASSRLS. Set tenant/actor context transaction-locally using the signed-context contract in identity migration 003. RLS helpers verify the HMAC against a protected key registry; never grant runtime SELECT on that registry. Test RLS using actual app roles, pool reuse, missing signatures, spoofed GUCs, expired/rotated keys and cross-tenant joins. Configure encryption at rest, TLS, PITR backups, HA and restore drills.

## Evidence

GitHub Actions provisions PostgreSQL 16 and NATS JetStream, applies migrations, creates a non-owner/non-BYPASSRLS test role, and exercises live adapter paths. This is CI integration evidence, not a deployed environment. The Kubernetes manifests in this directory are templates, not a live cluster deployment. The repository does not yet contain a production worker image, KMS integration, cluster, CNI policy test, external identity-provider integration, process sandbox verification or independent security assurance. Replace placeholders and test the actual deployment before production use.
