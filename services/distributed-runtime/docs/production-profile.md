# AXIS Distributed Worker Production Profile (Proposed)

## Workload boundary

Run each worker in a separate container/pod under a non-root UID, read-only root filesystem, RuntimeDefault seccomp, no privilege escalation, no Linux capabilities, no service-account token, bounded CPU/memory and a small writable temporary volume. Do not mount host paths, Docker sockets, cloud instance credentials or developer credentials.

## Network boundary

Apply default-deny ingress and egress. Permit only authenticated broker and required database/audit endpoints. Prefer a broker-only worker with all durable state mediated by trusted services; if direct database access is required, restrict it to the minimum schema and operations. NetworkPolicy is only effective with a supporting CNI and does not replace mTLS, workload identity or egress firewall controls.

## Secrets

Inject short-lived credentials through a managed secret provider or workload identity. Never put secrets in image layers, source control, environment dumps, logs or Skill payloads. Rotate signing keys and broker credentials. HMACEnvelopeSigner is a test/reference signer; use KMS/HSM-backed asymmetric workload signing in production.

## Scheduling and reliability

Use a visibility lease longer than the enforced execution deadline, heartbeat/lease renewal, bounded concurrency, bounded retries with exponential backoff and jitter, poison-message DLQ, tenant quotas, queue-age alarms and graceful shutdown. The current reference processor does not implement polling, heartbeat, cancellation or backoff calculation; host worker supervisor must provide them.

## Evidence

The Kubernetes manifests in this directory are templates, not a live cluster deployment. The repository does not yet contain a built worker image, broker adapter, PostgreSQL execution adapter, KMS integration, cluster, CNI policy test or runtime attestation. Replace all placeholders and test the actual deployment before any production use.
