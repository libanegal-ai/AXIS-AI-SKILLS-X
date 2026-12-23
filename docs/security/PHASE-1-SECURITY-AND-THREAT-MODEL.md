# AXIS Phase 1 Security Architecture & Threat Model

**Document ID:** AXIS-SEC-P1-001  
**Version:** 1.0  
**Status:** Proposed Phase 1 Security Baseline — subject to independent review, implementation and validation  
**Applies to:** AXIS Universal Global Mobility Intelligence Infrastructure and the linked AXIS AI Skills registry/runtime  
**Repository:** `AXIS-AI-SKILLS-X`  
**Last updated:** 23 December 2026

> **Evidence statement:** This document defines a proposed security architecture and threat-model baseline. It is not evidence that the controls have been implemented, tested, independently assessed, certified or approved for production. Each control must be mapped to implementation evidence and test results before it is described as operational.

---

## 1. Executive security position

AXIS is intended to provide a governed intelligence, integration and orchestration layer across mobility domains. It must be designed on the assumption that users, tenants, integrations, data feeds, AI outputs, third-party dependencies and Skills may be faulty, compromised or malicious.

Security is therefore a system property, not a prompt, model setting or single perimeter control. The proposed baseline uses:

1. **Zero-trust access:** authenticate and authorise each request; do not trust network location.
2. **Tenant isolation by design:** enforce tenant context and object-level authorisation in every service and data access path.
3. **Least privilege:** grant only the permissions, tools, data and execution resources needed for a defined task.
4. **Explicit execution governance:** treat Skills and model outputs as untrusted input; use policy enforcement outside the model.
5. **Defence in depth:** combine identity, application, database, runtime, infrastructure and operational controls.
6. **Evidence-led assurance:** record control owners, implementation evidence, tests, exceptions and residual risk.
7. **Human accountability:** require approval for high-impact, irreversible or safety-relevant actions.

AXIS is a software intelligence and workflow layer. It does **not** replace vehicle, aircraft, vessel, railway or equipment manufacturer safety systems, protection electronics, certified maintenance procedures, statutory inspections, accredited testing laboratories or qualified human decision-makers.

## 2. Scope and security objectives

### 2.1 In scope

- Accounts, authentication, password recovery, sessions and identity lifecycle.
- Organisations, tenants, memberships, roles, permissions and administrative actions.
- API gateway and service-to-service communication.
- Skills registry, manifests, publisher identity, versions, dependencies and licensing metadata.
- Skill execution runtime, model orchestration, tool invocation and external integrations.
- Data ingestion, storage, search, analytics, evidence records and audit trails.
- CI/CD, source repositories, build artefacts, deployment configuration and operational access.
- Security monitoring, incident response, backup, recovery and vulnerability management.

### 2.2 Out of scope for this baseline

- Certification or regulatory conformity assessment.
- Proof that any mobility-domain safety case is complete.
- Validation of any particular AI model, diagnostic algorithm or battery/mobility threshold.
- Security approval of third-party systems or customer infrastructure.
- A claim that the current repository contains deployed services or working controls.

### 2.3 Security objectives

| ID | Objective | Required outcome |
|---|---|---|
| SO-01 | Confidentiality | Prevent unauthorised disclosure of tenant, personal, commercial and operational data. |
| SO-02 | Integrity | Prevent unauthorised changes to identities, permissions, Skills, policies, records and execution outcomes. |
| SO-03 | Availability | Resist abuse and recover services and data within approved recovery objectives. |
| SO-04 | Tenant separation | Prevent cross-tenant access through APIs, background jobs, caches, search, exports and support tooling. |
| SO-05 | Safe execution | Constrain untrusted Skills and AI-generated plans to explicit policy and runtime boundaries. |
| SO-06 | Accountability | Attribute privileged actions and material decisions to an authenticated actor or service identity. |
| SO-07 | Traceability | Preserve provenance for Skill versions, data inputs, approvals and execution records. |
| SO-08 | Human control | Keep high-impact actions subject to defined human approval and escalation. |

## 3. System context and trust boundaries

### 3.1 Logical components

The following components are proposed logical boundaries; their listing does not imply implementation.

- **Client layer:** web, mobile, enterprise and developer interfaces.
- **Edge/API layer:** gateway, request validation, authentication enforcement, rate limits and routing.
- **Identity plane:** accounts, organisations, tenants, memberships, roles, permissions, sessions and recovery.
- **Control plane:** Skills registry, policy engine, approval workflow, version and publisher governance.
- **Execution plane:** isolated Skill workers, model orchestration, tool adapters and job queues.
- **Data plane:** relational database, object storage, search index, event stream, cache and analytics stores.
- **Integration boundary:** customer systems, mobility data providers, external APIs and third-party services.
- **Operations plane:** CI/CD, secrets management, monitoring, logging, backup and incident response.

### 3.2 Trust boundaries

| Boundary | Untrusted side | Protected side | Mandatory enforcement |
|---|---|---|---|
| TB-01 Client to edge | Browser, mobile app, scripts | API gateway | TLS, authentication, schema validation, rate limiting, abuse controls. |
| TB-02 Tenant to tenant | Requests and records from other tenants | Tenant-scoped services/data | Server-derived tenant context, object-level checks, database isolation controls. |
| TB-03 Registry to runtime | Skill package, manifest, dependencies | Execution environment | Provenance checks, policy evaluation, immutable version reference, sandbox. |
| TB-04 Model to tools | Model-generated text/plans | Privileged tools and APIs | Structured action schema, independent authorisation, allowlists, approval gates. |
| TB-05 AXIS to external provider | Third-party response and callbacks | AXIS services/data | Authentication, signature validation where supported, strict parsing, replay protection. |
| TB-06 Developer to production | Source changes and build artefacts | Production environment | Reviewed changes, protected branches, controlled deployment identity, audit. |
| TB-07 Operator to control plane | Human/admin session | Privileged administration | MFA, just-in-time access where feasible, least privilege, session and action logging. |

No trust boundary may be considered secure solely because traffic originates from an internal network or an AI agent.

## 4. Assets and security classification

| Asset | Examples | Proposed classification | Primary protection |
|---|---|---|---|
| Identity credentials | Password hashes, recovery challenges, session tokens | Restricted | Strong hashing, encryption, strict access, short-lived recovery tokens. |
| Tenant information | Organisation records, membership and business data | Confidential | Tenant isolation, access control, encryption, retention policy. |
| Secrets | API keys, signing keys, database credentials | Restricted | Managed secret store, rotation, no source-control or log exposure. |
| Skill packages | Source, manifests, dependencies, executable artefacts | Controlled / untrusted until approved | Provenance, review, scanning, version pinning, sandboxing. |
| Mobility evidence | Test records, service history, provenance and operational events | Confidential or regulated by context | Integrity, provenance, access control and retention governance. |
| Policies and permissions | Role assignments, tool policies, approval rules | Restricted | Change control, separation of duties, audit. |
| Audit records | Authentication, admin, approval and execution events | Restricted | Append-only design, integrity protection, restricted access. |
| Model prompts/outputs | User input, retrieved content, generated plans | Context-dependent; treat as untrusted | Data minimisation, injection-aware handling, output validation. |
| Build artefacts | Images, packages, deployment manifests | Controlled | Trusted build pipeline, provenance and integrity verification. |

Classification must be confirmed against applicable customer contracts and legal obligations before production use.

## 5. Threat actors and abuse cases

The threat model assumes the possibility of:

- External attackers seeking account takeover, data theft, service disruption or financial abuse.
- Malicious or compromised tenant users attempting privilege escalation or cross-tenant access.
- Compromised administrator or developer credentials.
- Malicious Skill publishers, compromised packages or dependency maintainers.
- Benign publishers whose Skills contain vulnerabilities or unsafe defaults.
- Prompt-injection content embedded in documents, data feeds, web pages, tool responses or Skill descriptions.
- Compromised integration providers or forged callbacks.
- Insider misuse, accidental disclosure or unsafe operational changes.
- Automated bots abusing public APIs, registration, execution or recovery flows.

Threat actors are not assumed to have identical capabilities. Risk scoring must account for exposure, exploitability, impact, detectability and the mobility context.

## 6. Identity, authentication and session security

### 6.1 Authentication baseline

Proposed controls:

- Use a mature identity implementation supporting OAuth 2.0 / OpenID Connect where appropriate; do not invent a custom authentication protocol.
- Require MFA for administrators, operators, publishers and other privileged roles. Offer phishing-resistant methods where feasible.
- Store passwords only using a modern, parameterised password-hashing scheme with per-password salts and an appropriate work factor.
- Use secure, HttpOnly, SameSite cookies for browser sessions where cookie-based sessions are selected; apply CSRF protection.
- Keep access tokens short-lived and audience- and scope-restricted. Rotate refresh tokens and detect reuse.
- Apply rate limits, progressive delays and abuse detection to login, registration and recovery endpoints.
- Avoid account enumeration in externally visible authentication and recovery responses.
- Re-authenticate for sensitive operations, including credential changes, privilege changes and high-risk administrative actions.

### 6.2 Global password recovery policy

**Approved product policy:** a successful global password reset changes the account-wide credential and invalidates that account's active sessions across all tenants.

Required security behaviour:

1. Recovery begins with a verified, single-use, unpredictable challenge delivered through an approved out-of-band channel.
2. Store only a protected representation of the challenge; never log or expose the raw token.
3. Bind the challenge to the account, purpose, issue time and expiry.
4. Enforce one-time use atomically; reject expired, replayed, superseded or incorrectly scoped challenges.
5. Apply request and verification rate limits and abuse monitoring.
6. On successful reset, update the global credential and revoke all sessions, refresh tokens and other revocable credentials covered by the account policy.
7. Notify the account through a trusted channel and create a security audit event.
8. Require re-authentication on all devices and tenants.
9. Provide a controlled support process that does not permit staff to bypass verification or reveal credentials.

The existing SQL migration contains a proposed global-reset function, but its presence is not proof that the recovery workflow is implemented or secure. Before deployment, review transaction boundaries, challenge verification, function ownership, SECURITY DEFINER behaviour, search_path hardening, EXECUTE grants, audit integrity and concurrency/replay behaviour.

### 6.3 Authorisation

- Deny by default.
- Separate authentication from authorisation.
- Enforce permissions server-side for every request and every object.
- Use roles for manageable bundles of permissions and attributes/policies for contextual decisions where necessary.
- Do not trust role, tenant, user or permission claims supplied in request bodies.
- Derive the authenticated principal from validated credentials and resolve tenant membership server-side.
- Separate platform administration, tenant administration, Skill publication, Skill execution and audit-reader permissions.
- Require dual control or explicit approval for selected high-impact changes.
- Re-evaluate authorisation for queued jobs at execution time; do not rely only on the permission state at enqueue time.

## 7. Multi-tenant isolation

Tenant isolation is a critical security property and must be enforced across every data path.

Required design controls:

- Derive tenant context from the authenticated principal and a validated membership, not from an untrusted header or body field alone.
- Include tenant scope in relevant database keys, unique constraints, queries, event metadata, cache keys, object paths and search filters.
- Use database row-level security (RLS) as a defence-in-depth control where supported; set tenant context transaction-locally and safely.
- Ensure connection pools cannot leak tenant context between requests.
- Use explicit tenant-scoped repository/service methods and deny unscoped access by default.
- Apply the same checks to background workers, scheduled jobs, exports, webhooks, analytics, support consoles and administrative APIs.
- Prevent insecure direct object references by checking both object identity and tenant authorisation.
- Test cross-tenant read, write, update, delete, search, export and asynchronous-job scenarios.
- Treat platform support access as privileged, time-bounded and audited.

RLS is not a substitute for application authorisation, and application filters are not a substitute for database controls. Both layers require tests.

## 8. API and integration security

Proposed controls:

- Enforce TLS for all external and internal service communication; use mutual TLS for service-to-service paths where justified.
- Validate request bodies, query parameters, headers and content types against strict schemas.
- Reject unknown or dangerous fields where practical; prevent mass assignment and unsafe deserialisation.
- Apply per-account, per-tenant, per-client and per-endpoint rate limits and quotas.
- Use idempotency keys for retryable state-changing operations; scope keys to principal, tenant and operation.
- Validate webhook authenticity, timestamps and replay windows; use signed callbacks where provider support exists.
- Restrict outbound network destinations and protect against SSRF, DNS rebinding and access to cloud metadata endpoints.
- Set request size, response size, pagination, timeout and concurrency limits.
- Use consistent error responses without stack traces, secrets or internal topology.
- Keep API versions explicit and deprecate safely.
- Store integration credentials in a managed secret store and scope them to the minimum required operations.

The current OpenAPI contract is a proposed interface specification. Its placeholder server URL must be replaced before deployment; the contract does not demonstrate that endpoints exist.

## 9. Skills registry, provenance and software supply chain

A Skill is executable or influential content and must be treated as untrusted until it passes the defined governance process.

### 9.1 Registration and publication

Each Skill should have:

- Stable Skill identifier and immutable version.
- Publisher identity and verified organisation association where applicable.
- Manifest validated against the versioned schema.
- Declared capabilities, permissions, data categories, network needs and resource limits.
- Explicit licence identifier and evidence that the licence permits the intended use.
- Dependency inventory and supported runtime requirements.
- Risk classification, review status and lifecycle status.
- Release notes, integrity digest and rollback/deprecation metadata.

### 9.2 Integrity and provenance

Proposed controls:

- Pin execution to an immutable Skill version and content digest; do not execute a mutable “latest” reference in production.
- Verify artefact integrity before execution.
- Introduce signed releases and build provenance when a suitable key-management and verification process is implemented.
- Record publisher, reviewer, build source, dependency versions and approval evidence.
- Scan source and dependencies for known vulnerabilities and malware using maintained tools.
- Review permissions and network access whenever a Skill version changes.
- Quarantine revoked, compromised or policy-violating versions and prevent new execution.
- Preserve an auditable link between an execution record and the exact Skill artefact/version used.

A checksum alone proves neither publisher identity nor benign behaviour. Signing and scanning reduce risk but do not guarantee safety.

### 9.3 Licensing and rights control

AXIS must not ingest, bundle, adapt, distribute or execute third-party code, datasets, documentation or content unless the licence or documented permission clearly permits the intended use, including commercial use where relevant.

- Record licence metadata and attribution obligations.
- Review copyleft, share-alike, source-disclosure and redistribution conditions.
- Exclude assets whose rights are unclear until written permission is obtained.
- Keep a reviewable record of provenance and approval.
- Do not treat public availability as permission to reuse.

## 10. AI, prompt injection and tool-use governance

Prompt injection and model manipulation are expected threat classes, not solved problems.

Required design principles:

1. Treat user input, retrieved documents, web pages, Skill descriptions, files, data feeds and tool responses as untrusted data.
2. Separate instructions from data in orchestration design; do not rely on prompt wording as the security boundary.
3. Keep policy enforcement outside the model. The model may propose an action; a deterministic authorisation layer must decide whether it is allowed.
4. Expose only allowlisted tools and narrowly scoped capabilities to each Skill or agent.
5. Validate every tool call against a typed schema, current permissions, tenant scope, policy and resource budget.
6. Never allow model output or Skill-originated content to grant permissions, alter roles, change tenant membership, disclose secrets or override policy.
7. Do not execute arbitrary shell commands, scripts or generated code in a privileged environment.
8. Use isolated workers with restricted filesystem, process, CPU, memory, time and network access.
9. Require human approval for high-impact, irreversible, financial, operational or safety-relevant actions.
10. Log action proposals, policy decisions, approvals, execution outcomes and relevant provenance without logging secrets.
11. Provide kill switches to suspend a Skill, tool, integration, model route or execution queue.
12. Test indirect prompt injection, tool-output manipulation, data exfiltration attempts, confused-deputy scenarios and multi-step escalation.

A model's confidence, explanation or refusal is not an authorisation decision and is not evidence that an action is safe.

## 11. Runtime isolation and execution policy

The proposed execution runtime should implement:

- Per-execution identity and short-lived credentials.
- Tenant- and Skill-scoped permissions.
- Ephemeral, isolated execution environments.
- Read-only base images and temporary workspaces where feasible.
- No host Docker socket, unrestricted host filesystem or privileged container mode.
- Default-deny network egress with explicit destination allowlists.
- CPU, memory, process, storage, concurrency and wall-clock quotas.
- Safe handling of temporary files and cleanup after execution.
- Explicit secret injection only for approved capabilities; no environment-wide secret exposure.
- Separate queues and worker pools for different trust/risk classes.
- Cancellation, timeout, circuit-breaker and quarantine controls.
- Runtime telemetry tied to execution ID, tenant, Skill version and policy decision.

Containerisation alone is not a complete sandbox. Higher-risk untrusted code may require stronger isolation such as microVMs or dedicated execution infrastructure, selected after threat and performance review.

## 12. Data protection, privacy and evidence integrity

- Collect only data necessary for a declared purpose.
- Define data ownership, permitted use, retention, deletion and export rules.
- Encrypt sensitive data in transit and at rest using managed key services where available.
- Separate encryption keys from the data they protect; restrict and audit key administration.
- Mask or redact personal data and secrets in logs, traces and support tooling.
- Apply access controls to search indexes, analytics stores, object storage and backups, not only the primary database.
- Define retention periods for raw telemetry, operational records, audit events and backups.
- Support verified deletion workflows where legally and contractually required, including derived stores and expiry of backup copies.
- Preserve evidence integrity through provenance, timestamps, access controls and tamper-evident audit mechanisms.
- Do not infer that an AI-generated assessment is a verified test result or certified safety determination.

For mobility-related decisions, retain source, timestamp, device/provider provenance, data-quality status, model/version context and human review where relevant. Domain-specific safety thresholds and operating rules must be validated for the relevant chemistry, vehicle, asset, environment and use case.

## 13. Secrets and cryptographic key management

- Never commit secrets, private keys, tokens or production credentials to source control.
- Use a managed secret store or key-management service for production secrets.
- Separate development, test and production credentials and environments.
- Apply least privilege and short validity periods to service credentials.
- Rotate credentials on a defined schedule and immediately after suspected compromise.
- Prefer workload identity or short-lived credentials over static keys.
- Restrict key export; use non-exportable keys where supported and appropriate.
- Record key creation, rotation, use and revocation events.
- Ensure logs, error messages, crash dumps and support bundles do not disclose secrets.
- Define emergency revocation and recovery procedures.

AI models, Skills and ordinary application code must never receive unrestricted access to platform signing keys or master credentials.

## 14. Logging, monitoring and audit

Security-relevant events should include:

- Authentication successes/failures, MFA changes and recovery attempts.
- Session creation, refresh, revocation and global reset completion.
- Membership, role, permission and tenant configuration changes.
- Skill submission, review, publication, version change, suspension and revocation.
- Policy decisions, tool requests, approval events and execution outcomes.
- Administrative access, secrets/key operations and deployment events.
- Data exports, bulk reads and sensitive record access.

Each event should carry a timestamp, event ID, actor/service identity, tenant context where applicable, action, target, outcome and correlation/execution ID.

Logging controls:

- Never record passwords, raw recovery tokens, access tokens, private keys or full secrets.
- Minimise personal and sensitive operational data in logs.
- Restrict log access and audit access to logs.
- Protect audit records against unauthorised modification and deletion.
- Synchronise system clocks and define retention and alerting rules.
- Alert on suspicious patterns, including repeated recovery attempts, privilege escalation, cross-tenant access denials, abnormal exports and unusual Skill execution.

Audit records support investigation; they do not by themselves prove that the recorded action was correct.

## 15. Infrastructure, CI/CD and release security

Proposed pipeline controls:

- Protect the main branch and require peer review for security-sensitive changes.
- Require automated tests and security checks before merge and deployment.
- Pin dependencies and build tools; review dependency updates.
- Scan dependencies, containers and infrastructure configuration.
- Generate an SBOM and build provenance when the pipeline supports it.
- Sign release artefacts and verify signatures before deployment when signing infrastructure is operational.
- Separate build, test and production environments and credentials.
- Use short-lived deployment identities and restrict production access.
- Keep infrastructure configuration reviewed and version-controlled.
- Store backups separately from production credentials and test restoration.
- Maintain rollback procedures and a documented emergency change path.

SBOM generation, signing, provenance verification and security scanning are target controls until pipeline configuration and successful run evidence are available.

## 16. STRIDE-oriented threat register

The following is an initial threat register, not a completed risk assessment. Likelihood and impact must be scored by the accountable security owner using the actual deployment context.

| ID | STRIDE class | Threat / abuse case | Proposed mitigations | Required verification evidence |
|---|---|---|---|---|
| T-01 | Spoofing | Account takeover through credential stuffing or stolen session | MFA, rate limits, secure sessions, token rotation, anomaly detection | Authentication and session security test report |
| T-02 | Spoofing | Forged password recovery or replayed reset challenge | Out-of-band verification, single-use challenge, expiry, atomic consumption | Recovery abuse and replay tests |
| T-03 | Tampering | User changes tenant or role identifiers in request | Server-derived identity, object-level checks, deny-by-default authorisation | Negative API authorisation tests |
| T-04 | Information disclosure | Cross-tenant record access via API, cache, search or export | Tenant scoping, RLS, tenant-aware cache keys, export checks | Cross-tenant isolation test suite |
| T-05 | Elevation of privilege | Role or permission escalation through admin endpoint | Least privilege, separation of duties, re-authentication, audit | Privilege escalation tests and role matrix |
| T-06 | Tampering | Malicious or compromised Skill package altered after review | Immutable version, digest verification, release approval, quarantine | Artefact integrity and revocation tests |
| T-07 | Tampering | Dependency compromise or malicious update | Pinned dependencies, vulnerability scanning, provenance, controlled updates | Dependency inventory and pipeline reports |
| T-08 | Information disclosure | Prompt injection causes tool to expose confidential records | Tool allowlists, per-call authorisation, data minimisation, output filtering | Prompt-injection and exfiltration test cases |
| T-09 | Elevation of privilege | Model-generated plan invokes privileged action | Deterministic policy engine, scoped tools, human approval | Tool-policy bypass and approval tests |
| T-10 | Denial of service | API, queue or Skill execution resource exhaustion | Rate limits, quotas, timeouts, backpressure, circuit breakers | Load and abuse testing |
| T-11 | Information disclosure | Secrets or personal data appear in logs or traces | Redaction, restricted log access, secret scanning | Log inspection and secret-leak tests |
| T-12 | Spoofing | Forged integration webhook or callback | Signature verification, timestamp window, replay protection | Webhook authenticity tests |
| T-13 | Tampering | Audit record altered or deleted by privileged actor | Append-only/tamper-evident storage, separation of duties | Audit integrity and access tests |
| T-14 | Denial of service | Ransomware, destructive operator action or storage failure | Isolated backups, restore drills, least privilege, recovery plan | Successful restore evidence and recovery exercise |
| T-15 | Elevation of privilege | CI/CD token compromise leads to production deployment | Protected environments, short-lived identity, approval gates | Deployment access review and pipeline tests |
| T-16 | Information disclosure | SSRF reaches internal services or metadata endpoints | Egress allowlists, URL validation, DNS/IP controls | SSRF and network boundary tests |
| T-17 | Tampering | Unsafe deserialisation or mass assignment alters protected fields | Strict schemas, allowlisted fields, safe parsers | Fuzzing and negative schema tests |
| T-18 | Repudiation | Privileged action cannot be attributed to an actor | Strong identity, correlation IDs, protected audit events | Audit completeness and attribution tests |

Risk treatment must be documented for each threat: mitigate, avoid, transfer or explicitly accept. Risk acceptance requires a named owner, rationale, expiry/review date and compensating controls.

## 17. Security verification and acceptance plan

No control is considered verified merely because it appears in this document or in a schema, migration or API contract.

### 17.1 Minimum Phase 1 verification

- Authentication, MFA, password hashing, recovery challenge expiry and replay prevention.
- Global reset revokes all account sessions across all tenants.
- Session rotation, logout, refresh-token reuse detection and revocation.
- Role/permission matrix and object-level authorisation.
- Tenant isolation across APIs, database queries, RLS, cache, search, jobs and exports.
- OpenAPI contract validation and API negative testing.
- Skill manifest schema validation and rejection of malformed or over-privileged manifests.
- Immutable Skill version selection and artefact integrity checks.
- Runtime sandbox escape resistance, network egress restrictions and resource quotas.
- Prompt-injection, tool misuse, data exfiltration and confused-deputy test scenarios.
- Secret scanning, dependency scanning and log redaction.
- Audit event completeness, access control and integrity.
- Backup restoration and incident-response tabletop exercise.

### 17.2 Release gates

A production release must not proceed until all applicable gates are met and evidenced:

1. **Architecture gate:** threat model reviewed and approved by accountable technical/security owners.
2. **Implementation gate:** critical controls implemented with traceable code/configuration references.
3. **Test gate:** automated and manual security tests completed; critical/high findings resolved or formally risk-accepted.
4. **Isolation gate:** independent cross-tenant tests pass for all exposed data paths.
5. **Runtime gate:** sandbox, egress, quotas and privileged-tool controls validated.
6. **Operations gate:** monitoring, alerting, backup, restore and incident procedures exercised.
7. **Supply-chain gate:** dependency and licence review complete; release artefacts traceable to reviewed source.
8. **Privacy/legal gate:** data purpose, retention, lawful basis/contractual obligations and transfer requirements reviewed as applicable.
9. **Mobility safety gate:** domain-specific hazards and human oversight assessed; no reliance on AXIS as a replacement for manufacturer controls or certified processes.
10. **Sign-off gate:** named accountable owners accept residual risks and approve the specific release scope.

## 18. Incident response and vulnerability management

Maintain a documented response process with:

- Severity classification and named incident commander.
- Triage, containment, eradication, recovery and post-incident review.
- Immediate revocation of compromised credentials, tokens, Skills, integrations or deployment identities.
- Ability to pause execution queues and disable a compromised Skill or tool.
- Preservation of relevant evidence with access restrictions and chain-of-custody records where needed.
- Customer, regulator and partner notification decisions based on applicable obligations and contractual terms.
- Vulnerability intake channel, reproducible triage, remediation SLAs and coordinated disclosure policy.
- Post-incident corrective actions tracked to closure.

Do not promise a notification deadline or regulatory outcome without reviewing the applicable jurisdiction and contract.

## 19. Ownership and accountability

| Control area | Accountable role (proposed) | Required artefact |
|---|---|---|
| Security architecture and risk | Security owner / architecture lead | Approved threat model and risk register |
| Identity and access | Identity service owner | Authentication and authorisation test evidence |
| Tenant isolation | Platform/data owners | Isolation design and independent test report |
| Skills governance | Registry owner | Publisher, licence, review and revocation records |
| Runtime security | Runtime/platform owner | Sandbox configuration and test evidence |
| AI/tool policy | AI governance owner | Tool policy, approval matrix and adversarial tests |
| Data protection | Data protection owner | Data inventory, retention and access policy |
| CI/CD and supply chain | Engineering/release owner | Pipeline configuration, scan results and provenance |
| Incident response | Operations/security owner | Runbooks and exercise reports |
| Mobility safety | Relevant domain safety owner | Domain-specific hazard analysis and human oversight case |

Named individuals and approval dates must be assigned before production release.

## 20. Open decisions and implementation dependencies

The following require explicit design decisions before implementation is considered complete:

- Identity provider and exact OAuth/OIDC deployment profile.
- MFA methods and privileged-access policy.
- Session/token lifetime, rotation and revocation model.
- Database RLS strategy and tenant context propagation.
- Runtime isolation technology and network egress architecture.
- Skill publisher verification and release approval workflow.
- Signing keys, artefact signing and provenance infrastructure.
- Secrets manager and encryption key ownership.
- Audit storage integrity and retention.
- Data classification, retention, deletion and backup expiry.
- Security monitoring provider, alert ownership and response coverage.
- Recovery time and recovery point objectives.
- Independent penetration testing scope and release approval authority.

## 21. Relationship to Phase 1 engineering artefacts

This threat model is intended to be read with:

- `docs/engineering/AXIS-MIB-005-v5.0.md` — Master Implementation Blueprint.
- `standards/skill-manifest/skill-manifest.schema.json` — Universal Skill Manifest schema.
- `services/identity/migrations/001_initial_identity_registry.sql` — proposed identity registry migration.
- `standards/api-contracts/openapi.yaml` — proposed Phase 1 API contract.

These artefacts are design inputs. They are not substitutes for implementation, code review, execution tests or independent security assessment.

## 22. Final security statement

AXIS should progress through controlled engineering stages: design, implementation, automated verification, independent security review, controlled pilot and separately approved production release.

Until evidence exists, all controls in this document remain **proposed**. No statement in this document should be interpreted as a claim of security certification, regulatory approval, production readiness, complete protection against attack or validated mobility safety.

**Document end.**
