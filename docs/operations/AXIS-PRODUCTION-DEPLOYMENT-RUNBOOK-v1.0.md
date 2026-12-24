# AXIS Production Deployment & Assurance Runbook v1.0

**Status: deployment template only — no production environment has been provisioned or deployed from this repository.**

## Included baseline
- Kubernetes restricted namespace and non-root HTTP host Deployment.
- Read-only root filesystem, dropped Linux capabilities, seccomp RuntimeDefault and bounded resources.
- Liveness `/healthz` and fail-closed readiness `/readyz`.
- Three replicas, PDB and CPU/memory HPA.
- Default-deny ingress/egress NetworkPolicy with explicitly labelled ingress, egress gateway and PostgreSQL namespaces.
- TLS Ingress placeholder.
- External Secrets Operator mapping for OIDC issuer/JWKS/audience, KMS key reference and database URL.
- PrometheusRule alerts based on kube-state-metrics availability/restarts.

## Mandatory prerequisites — do not apply placeholders
1. Build and sign a reviewed immutable image; pin by digest. This repository currently does not supply a production HTTP-host image or a complete concrete cloud composition bootstrap.
2. Provision Kubernetes with restricted Pod Security, ingress controller, cert-manager/TLS certificate, Prometheus Operator and kube-state-metrics.
3. Provision an approved External Secrets Operator ClusterSecretStore. Populate OIDC issuer, JWKS URL, audience, KMS key reference and database URL in an external secret manager. No secrets belong in Git.
4. Provision production PostgreSQL, apply reviewed migrations in order, create least-privilege roles/grants, enable signed tenant context, test tenant isolation and restore.
5. Implement the concrete OIDC provider, cloud KMS/HSM signing/verification adapters and approved egress gateway. The code currently defines interfaces; it does not provision these services.
6. Implement a dependency readiness callback covering DB connectivity, migration level, OIDC/JWKS reachability, KMS key status and required queues. Until injected, `/readyz` deliberately returns 503.
7. Configure backup encryption, immutable/off-site retention, scheduled backup, restore rehearsal, RPO/RTO, alert routing and incident on-call. The manifests do not claim a backup job or successful restore.
8. Complete staging acceptance, privacy/domain-safety review, penetration testing and independent security review.

## Release procedure
- Replace the image tag with an immutable signed image digest and the domain/secret-store placeholders with approved values.
- Review NetworkPolicy selectors against the actual cluster labels and ingress/e-gateway architecture.
- Run manifest validation (`kubectl kustomize deploy/kubernetes` and policy-as-code checks) in a controlled environment.
- Apply to staging only; verify readiness, tenant isolation, revocation, rate limits, logging, backups and rollback.
- Collect signed evidence for every gate in `services/production_readiness/src/gates.py`, bound to the exact release commit SHA.
- Production approval requires every gate to pass and independent evidence verification. A green CI run is not a production approval.

## Monitoring limitations
The HTTP host now exposes bounded-cardinality request counters and duration histograms at `/metrics`; PrometheusRule includes Kubernetes availability/restarts plus application 5xx-rate and p95-latency alerts. Queue depth, database saturation, KMS failures, webhook delay, reconciliation exceptions and security events still require dedicated exporters, dashboards, alert routing and operational runbooks. The templates have not been installed in a live cluster.
