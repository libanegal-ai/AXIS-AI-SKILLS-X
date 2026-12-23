# AXIS Sandbox Production Hardening & Security Verification v0.1.0

**Status:** Security engineering baseline and release-gate assessment — NOT production approval  
**Scope:** Skills Policy → Skills Runtime → Secure Sandbox Broker → Docker backend → Trusted Runner → durable job store and reconciliation  
**Repository:** `libanegal-ai/AXIS-AI-SKILLS-X`

## 1. Executive decision

The repository contains a useful test-oriented execution chain and unit-level controls. It is **not approved for production execution of untrusted Skills**.

The present evidence is limited to source review and automated tests using injected/fake adapters. It does not demonstrate a hardened Docker host, rootless daemon, real kernel isolation, live PostgreSQL/RLS behaviour, durable backend result recovery, production identity integration, or independent penetration/security testing.

Production remains blocked until every P0 gate in this document is implemented, tested in the target environment, independently reviewed, and signed off by the accountable security owner.

## 2. Current control inventory

| Control | Repository evidence | Assessment |
|---|---|---|
| Tenant/actor identity and permission checks | Policy, runtime, broker adapters | Implemented in code paths; production identity binding not verified |
| Deny-by-default policy and human approval checks | Skills Policy Engine | Unit-tested; trusted approval capture/authentication remains host responsibility |
| Package integrity and bounded ZIP parsing | Package verifier and runner | Unit-tested; digest inputs are not publisher authentication |
| Network disabled in Docker create request | Docker backend | Requested by adapter; real daemon/network isolation not verified |
| Non-root UID/GID, read-only root, dropped capabilities | Docker backend and runner image | Requested/configured in code; actual runtime state not independently inspected |
| CPU, memory, PID and timeout bounds | Docker backend and runner | Configuration present; enforcement not tested against a real daemon here |
| Durable tenant job reservation | PostgreSQL job store and migration | Fake-adapter tests only; no live PostgreSQL/RLS/concurrency evidence |
| Audit before dispatch | Broker/job-store interfaces | Adapter contract exists; live durability and failure semantics unverified |
| Reconciliation without automatic replay | Reconciler | Implemented; Docker's removed-container lifecycle leaves some crash windows unresolved |
| Image supply-chain trust | Digest-pinned image reference | Digest pinning only; signature, provenance, SBOM and vulnerability policy absent |
| Output contract | Bounded JSON object | No per-Skill output-schema validation |
| Production isolation | Docker host/daemon | Not configured or independently reviewed |

## 3. Threat model

### Assets
- Tenant data, Skill inputs/outputs, evidence and execution metadata.
- Identity tokens, approval records, secrets and service credentials.
- Package bytes, manifests, runner image and image build provenance.
- Job state, idempotency records, audit events and billing/quota counters.
- Host kernel, Docker daemon, runner host and other tenant workloads.

### Trust boundaries
1. User/client → authenticated AXIS API.
2. API → tenant-scoped registry and policy adapters.
3. Runtime → sandbox broker.
4. Broker → Docker daemon/control plane.
5. Runner → untrusted Skill package.
6. Sandbox → tenant job store, audit ledger and recovery worker.
7. Build pipeline → runner image registry and deployment environment.

### Principal threats
- Cross-tenant reads/writes or confused-deputy execution.
- Malicious Skill attempting host escape, filesystem access, process abuse or denial of service.
- Network exfiltration, metadata-service access or lateral movement.
- Secret exposure through environment, mounts, logs, process arguments or image layers.
- Package path traversal, archive bombs, malformed manifests or parser abuse.
- Image substitution, compromised build dependencies or mutable tags.
- Replay, duplicate execution, quota overspend or race conditions.
- Lost/ambiguous execution outcome after process or worker crash.
- Audit omission, tampering, delayed persistence or sensitive-data leakage.
- Malicious output interpreted as trusted instructions or unsafe downstream actions.

## 4. P0 production blockers

### P0.1 — Isolated execution host
- Use a dedicated, disposable worker pool; do not share the Docker host with application services or sensitive workloads.
- Prefer rootless Docker or a separately isolated VM/microVM boundary. If rootful Docker is retained, document the daemon/host as a high-trust security boundary and obtain independent approval.
- The API/application runtime must never receive the Docker socket or equivalent daemon-admin credentials.
- Restrict daemon access to a narrowly scoped worker controller; enforce host firewalling and management-plane separation.
- Validate cgroups v2, user namespaces, namespaces, seccomp and AppArmor/SELinux availability and effective policy on the actual host.
- Use a reviewed seccomp profile; do not rely only on Docker defaults.
- Disable host networking, privileged mode, host PID/IPC, devices, host mounts and Docker socket mounts.
- Enforce per-job CPU, memory, PID, disk/inode, open-file, process-count, wall-clock and output limits.
- Verify actual container settings and host enforcement with adversarial integration tests.

### P0.2 — Network and secrets
- Enforce egress denial at the host/network layer, not only with a Docker API flag.
- Deny cloud metadata endpoints and internal control-plane ranges explicitly.
- No secrets, credentials, tokens, host environment or cloud instance identity may enter Skill containers.
- Keep registry-pull credentials outside the container and use short-lived least-privilege credentials.
- Test DNS, IPv4, IPv6, Unix sockets, metadata endpoints and alternate network paths from a real container.

### P0.3 — Image and package supply chain
- Build from an approved immutable base digest and record its source, platform/architecture and approval.
- Generate an SBOM; scan OS packages and dependencies; define vulnerability severity and exception policy.
- Sign runner images and verify signatures/provenance at deployment/admission time.
- Pin build actions and external build dependencies to reviewed immutable commits/digests.
- Separate image build, approval and deployment permissions.
- Verify Skill package publisher identity/signature and provenance independently of caller-supplied SHA-256 values.
- Reject unapproved runtimes, native extensions and undeclared dependencies.

### P0.4 — Durable execution and recovery
- The current Docker adapter removes containers after execution. If the broker crashes after dispatch and before persisting the result, a later lookup may return `not_found`; that is not proof the Skill did not run.
- Add a durable backend execution record independent of the disposable container (for example, a worker controller/queue record keyed by tenant + idempotency key).
- Persist backend execution identity before dispatch is considered accepted; provide authoritative query for every uncertain state.
- Do not automatically replay an ambiguous execution. Keep it unresolved until a trusted controller establishes the outcome.
- Test process kill, host reboot, daemon restart, DB outage, audit outage and network partition at every dispatch/commit boundary.

### P0.5 — Audit and policy consistency
- Ensure pre-dispatch audit is durably committed before any side effect.
- Persist post-execution outcome and audit atomically where possible; otherwise use a transactional outbox and reconciliation.
- Redact secrets and sensitive payloads from logs and audit events; store digests and references rather than raw data.
- Enforce atomic quota reservation/settlement. The current policy usage read is not an atomic reservation and can race under concurrent requests.
- Bind approvals to tenant, actor, exact Skill version, canonical input digest, requested scopes, expiry and one-time consumption.
- Verify approver identity and MFA using the trusted identity provider, not caller-provided flags alone.

### P0.6 — Tenant and database isolation
- Run live PostgreSQL migration tests with the exact production role.
- Prove RLS is enabled and forced; application role is not table owner and has no BYPASSRLS.
- Review explicit grants, transaction-local tenant context, connection pooling reset behaviour and audit permissions.
- Run concurrent cross-tenant isolation tests and idempotency collision tests against PostgreSQL.
- Validate retention, deletion, backup, restore and data residency requirements.

## 5. P1 hardening requirements

- Validate Skill outputs against a declared JSON Schema and reject oversized, deeply nested or pathological output.
- Apply strict input/output schemas, maximum nesting, string lengths and collection sizes.
- Add malware/static analysis and dependency/license review before a Skill can enter `approved_for_testing`.
- Add per-tenant concurrency limits, queue back-pressure, fair scheduling and abuse throttles.
- Add immutable audit retention, tamper-evident chaining or external append-only storage.
- Add observability for denials, timeouts, cleanup failures, unresolved jobs and policy/quota anomalies.
- Define incident response, kill switch, runner/image revocation and tenant credential rotation.
- Conduct independent threat modelling, code review, penetration testing and container-escape assessment.

## 6. Required verification evidence

| Test | Required evidence | Release condition |
|---|---|---|
| Real runner image build | Build log, image digest, SBOM, signature/provenance | Pass |
| Real container execution | Smoke test and effective runtime configuration | Pass |
| Network isolation | Adversarial IPv4/IPv6/DNS/metadata tests | Pass |
| Filesystem isolation | Host path, socket, device and mount escape tests | Pass |
| Resource controls | CPU, memory, PID, disk, timeout and output stress tests | Pass |
| Tenant isolation | Live PostgreSQL RLS and concurrent tenant tests | Pass |
| Idempotency and quotas | Concurrent duplicate calls and atomic budget reservation tests | Pass |
| Crash recovery | Fault injection across dispatch and persistence windows | Pass |
| Audit durability | DB/audit outage and transactional-outbox recovery tests | Pass |
| Supply chain | Signed image, verified provenance, SBOM and vulnerability report | Pass |
| Independent review | Written security assessment and tracked remediation | Approved |

## 7. Release decision

Until all P0 requirements and the applicable P1 requirements are closed:

- Keep sandbox execution restricted to test environments.
- Do not run untrusted third-party Skills or customer production workloads.
- Do not claim production readiness, container escape resistance, security certification or compliance assurance.
- Keep human approval and tenant policy controls enabled.
- Treat any unknown backend outcome as unresolved; never silently retry.

**Approval fields (must be completed by accountable owners):**
- Security owner:
- Platform/operations owner:
- Data protection owner:
- Independent reviewer:
- Approved runner image digest:
- Approved worker host/daemon profile:
- PostgreSQL/RLS verification report:
- Penetration test report:
- Decision and date:

## 8. Repository implementation references

- `services/skills_policy/`
- `services/skills_runtime/`
- `services/skills_pipeline/`
- `services/secure_sandbox/src/sandbox_broker.py`
- `services/secure_sandbox/src/docker_backend.py`
- `services/secure_sandbox/src/sandbox_reconciler.py`
- `services/secure_sandbox/src/postgres_job_store.py`
- `services/secure_sandbox/runner/`
- `.github/workflows/axis-trusted-runner-image.yml`

This document is an engineering risk and verification baseline. It is not a penetration-test report, certification, legal opinion or production approval.
