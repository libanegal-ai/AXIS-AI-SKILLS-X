# AXIS KMS & High-Availability Production Security Baseline v1.0

**Document ID:** AXIS-KMSHA-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** KMS signer adapter and unit tests implemented; cloud KMS, workload identity and HA deployment remain unprovisioned.

## 1. Purpose

This baseline adds an asymmetric KMS signer adapter, documents key rotation, and defines HA/recovery controls for PostgreSQL, NATS JetStream and workers. It does not claim that a live cloud account, KMS key, HSM, Kubernetes cluster or managed database has been provisioned.

## 2. KMS signer

The module services/distributed-runtime/src/kms_signer.py implements an injectable AWS KMS client adapter:
- SHA-256 digest mode with ECDSA_SHA_256 and an ECC_NIST_P256 SIGN_VERIFY key.
- Signature envelope format axis-kms-v1:<key-id>:<signature>.
- Verification key IDs are resolved only through an explicit allow-list.
- Supports rotation overlap: new key signs while active and retained keys verify.
- Unknown IDs, malformed signatures and KMS errors fail closed.
- No private key material or cloud credentials are accepted by the module.

The cloud client must obtain short-lived credentials through workload identity, not static access keys or repository secrets. The IAM policy file is a template; replace all placeholders and bind the policy to a specific workload role.

### Provisioning requirements

1. Create an asymmetric KMS key with KeyUsage SIGN_VERIFY, KeySpec ECC_NIST_P256 and SigningAlgorithm ECDSA_SHA_256.
2. Restrict kms:Sign to the dispatcher/approved signing workload and kms:Verify to workers.
3. Use workload identity and short-lived credentials; prohibit static keys.
4. Maintain retained verification key IDs for the maximum envelope TTL, delayed retry horizon, broker retention and approved replay window.
5. Log KMS administrative/key-use events to protected audit storage and alert on policy changes or anomalous signing volume.
6. Test key disablement, revocation, regional outage and recovery.

The unit tests use a fake KMS client. They do not call AWS KMS and do not establish HSM assurance, cryptographic certification, IAM correctness or key custody.

## 3. Key rotation

- Provision a new asymmetric key and verify its key policy.
- Add its ID to worker verification allow-lists while retaining the old key.
- Switch dispatcher signing to the new key.
- Observe verification and queue drain.
- Remove the old key only after queue/replay inventory is empty and security owner approval is recorded.
- For compromise, disable/revoke the key, quarantine outstanding envelopes, rotate credentials and investigate audit evidence.

Never reuse signing keys for tenant-context HMAC, database encryption or unrelated purposes.

## 4. High-availability topology

Recommended target topology; provider and deployment selection remain open:
- PostgreSQL: managed HA primary, appropriate replica policy, encrypted storage, point-in-time recovery and tested restore.
- NATS JetStream: at least three nodes across independent failure domains, file storage, replication factor 3 and explicit account/subject permissions.
- Workers: stateless replicas across failure domains, readiness/liveness probes, graceful shutdown and autoscaling based on queue age/consumer lag.
- Outbox relay: multiple replicas using database row leases and idempotent publish.
- Secrets: external secret manager/workload identity; no plaintext secrets in Git.
- Network: default deny, private endpoints, TLS/mTLS, egress allow-list and audited admin access.

Do not place all database and broker replicas in one failure domain. Validate actual provider durability and failover guarantees.

## 5. Kubernetes production requirements

Existing worker Deployment and NetworkPolicy remain templates. Before deployment add:
- PodDisruptionBudget, topology spread constraints, priority and autoscaling policy.
- Startup/readiness/liveness probes and bounded dependency timeouts.
- Graceful termination: stop fetching, finish or record current lease, then acknowledge or allow lease expiry.
- Non-root, read-only root filesystem, seccomp RuntimeDefault, dropped capabilities and no privilege escalation.
- Signed immutable image digest, SBOM, vulnerability scan and admission policy.
- Secrets from an external provider/operator, not inline manifest values.

## 6. Resilience controls

PostgreSQL:
- Encrypted backups and point-in-time recovery; validate restore in an isolated environment.
- Monitor replication lag, connection saturation, deadlocks, RLS denials, outbox backlog and oldest queued job.
- Test primary failover, reconnect, rollback and replay.
- Apply migrations using a controlled migration identity, never runtime role.

NATS JetStream:
- Three-node cluster across separate zones/failure domains where available.
- TLS/mTLS, account isolation, subject permissions, bounded stream retention.
- Monitor stream capacity, consumer pending, redeliveries, ack pending and node health.
- Test node loss, leader election, storage exhaustion, restart and duplicate publication.

## 7. Recovery objectives

RPO/RTO values must be agreed with service owners and measured in drills; do not infer them from provider defaults. Define per environment backup retention, recovery point/time objectives, queue replay, poison-message handling, key recovery ownership and incident escalation. Run quarterly restore/failover exercises and record measured results.

## 8. Release gates

1. Provision actual asymmetric KMS/HSM key and workload identity.
2. Execute integration tests against a non-production KMS key.
3. Validate least-privilege IAM and key policies.
4. Run real NATS three-node cluster and failure drills.
5. Configure PostgreSQL HA/PITR and collect successful restore evidence.
6. Deploy signed worker image with sandbox and admission controls.
7. Test broker/database/KMS outage, failover, replay, poison messages and graceful termination.
8. Complete independent security review, threat-model update and release approval.

## 9. Evidence discipline

Passing fake-client tests proves only tested adapter control flow. Templates prove intended configuration only. No production cloud resource, HSM, Kubernetes cluster, multi-zone HA, RPO/RTO, backup restore, independent security review or regulatory assurance is claimed.
