# AXIS Global Mobility Cybersecurity, Zero-Trust & Defence Architecture

**Document ID:** AXIS-ZT-001  
**Version:** 1.0  
**Status:** Proposed Engineering Specification — Subject to Threat-Led Review, Security Testing, Domain Validation and Operational Approval  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/security/AXIS-ZT-001-v1.0.md`

---

## 1. Purpose

This document defines a proposed cybersecurity and defence architecture for AXIS Universal Global Mobility Intelligence Infrastructure. It establishes security principles, trust boundaries, defensive controls, detection and response capabilities, and assurance gates for a multi-tenant platform connecting mobility data, external systems, AI services, agents, edge nodes and partner organisations.

It complements the existing AXIS security and engineering specifications, including the security threat model, API security, data security, software supply-chain security, AI runtime, identity, protocol and trust architectures. It does not replace those documents or prove that the controls described here have been implemented.

The architecture applies to the seven AXIS mobility domains:
1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

## 2. Security objectives

AXIS security engineering should protect:
- Confidentiality of personal, commercial, operational and security-sensitive data.
- Integrity of identity, evidence, telemetry, models, decisions and audit records.
- Availability and recoverability of approved platform services.
- Isolation between tenants, organisations, environments and workloads.
- Authenticity and accountability of users, devices, services and agents.
- Lawful, purpose-limited collection, processing and sharing.
- Safety boundaries between advisory intelligence and operational control.
- Traceability of security decisions and incident response.

Security objectives must be translated into measurable requirements for each service and deployment profile.

## 3. Scope and exclusions

### 3.1 In scope
- Zero-trust access architecture.
- Identity, device and workload trust.
- Network and service segmentation.
- Tenant and data isolation.
- API, application and infrastructure defence.
- AI and agent security.
- Edge and integration security.
- Security monitoring and incident response.
- Resilience, backup and recovery.
- Vulnerability, configuration and supply-chain management.
- Security testing and assurance gates.

### 3.2 Exclusions
This architecture does not authorise AXIS to:
- Connect to or control safety-critical operational technology without separate operator authorisation, hazard analysis and domain approval.
- Bypass manufacturer safeguards, protection electronics or access controls.
- Perform offensive testing against systems without written scope and permission.
- Claim immunity from cyberattack or guarantee uninterrupted service.
- Treat compliance with a framework as certification or independent assurance.
- Use security monitoring as a justification for unnecessary surveillance or excessive personal-data collection.

## 4. Security architecture principles

1. **Verify explicitly:** Authenticate and authorise each access request using current context.
2. **Least privilege:** Grant only the minimum permissions and duration required.
3. **Assume breach:** Design for compromised credentials, workloads and network segments.
4. **Layered defence:** No single control is treated as sufficient.
5. **Secure defaults:** Deny access unless a policy explicitly permits it.
6. **Strong isolation:** Separate tenants, environments, workloads and sensitive data.
7. **Evidence-led response:** Preserve reliable telemetry and incident evidence.
8. **Privacy by design:** Minimise collection and exposure.
9. **Safe AI:** Treat model outputs and tool actions as untrusted until validated.
10. **Recoverability:** Design, test and document restoration and continuity.
11. **Rights-aware engineering:** Use only software, datasets, standards and content whose licences or documented permissions allow the intended use, including commercial use where applicable.
12. **Safety separation:** Keep platform intelligence separate from safety-critical control and protection functions.

## 5. Zero-trust reference architecture

Zero trust is an access-control and architecture approach, not a product or a one-time network configuration.

Every request should be evaluated using:
- Principal identity and authentication strength.
- Device or workload identity and posture, where applicable.
- Requested resource and operation.
- Tenant and organisation context.
- Purpose and data classification.
- Environmental and session risk signals.
- Policy version and decision timestamp.
- Required approval or step-up authentication.

The enforcement path should separate:
- **Policy administration:** Approved policy definitions and governance.
- **Policy decision:** Evaluation of identity, resource, context and permissions.
- **Policy enforcement:** Gateway, service, database or workload boundary that permits or denies the operation.
- **Audit:** Evidence of the decision and relevant context.

A successful login must not automatically grant broad access to downstream services.

## 6. Identity and access control

Use the AXIS identity architecture as the source of account and tenant identity policy. This document defines the security controls around its use.

Required controls:
- Unique user, service, agent and device identities.
- Strong authentication appropriate to risk.
- Multi-factor authentication for privileged and sensitive access.
- Role- and attribute-based authorisation where justified.
- Explicit tenant and resource scoping.
- Session expiry, revocation and reauthentication.
- Privileged access management and just-in-time elevation.
- Secure account recovery and credential lifecycle.
- Protection against credential stuffing, brute force and session theft.
- Auditable administrative actions.

### 6.1 Global password reset policy

The approved AXIS product policy is account-wide global password recovery: a successful global password reset changes the global credential and invalidates sessions across all tenants.

Security requirements for implementation:
- Verify the account recovery claimant using an independently reviewed recovery process.
- Use single-use, time-limited recovery tokens.
- Avoid account enumeration in public recovery responses.
- Invalidate existing sessions and refresh credentials across all tenants after successful reset.
- Revoke or rotate relevant recovery artefacts.
- Notify the account holder through verified channels where supported.
- Record the event in a protected audit trail.
- Apply rate limits and anomaly detection.
- Require step-up verification for sensitive account changes.
- Test concurrent sessions, token replay, race conditions and cross-tenant invalidation.

This records an approved product policy, not evidence that the recovery flow has been implemented, independently reviewed or proven secure. Security review remains a release gate.

## 7. Tenant isolation and multi-tenancy defence

Tenant isolation must be enforced at multiple layers:
- API authentication and authorisation.
- Service-level resource ownership checks.
- Database access policies and tenant-scoped queries.
- Object storage paths and access policies.
- Cache keys and cache access controls.
- Search indexes and query filters.
- Message topics, queues and consumer permissions.
- Analytics and export pipelines.
- Logs, backups and administrative tools.

Controls:
- Derive tenant context from authenticated claims and trusted server-side policy, not user-supplied identifiers alone.
- Enforce tenant ownership at every resource access.
- Prevent cross-tenant object reference and insecure direct object reference vulnerabilities.
- Use automated negative tests attempting cross-tenant reads, writes, exports and background-job access.
- Separate privileged support access with approval, purpose and audit.
- Avoid shared caches or indexes that can leak data across tenants.
- Define break-glass access with strict expiry and retrospective review.

A tenant identifier in a request is not itself proof of tenant membership.

## 8. Network, infrastructure and service defence

Adopt explicit segmentation between:
- Public ingress and edge protection.
- API gateway and application services.
- Internal service-to-service communication.
- Data stores and message infrastructure.
- AI execution and model-serving environments.
- Management and administrative plane.
- Build, deployment and production environments.
- Partner integration zones.
- Edge-connected environments.

Security controls should include:
- Default-deny network policy.
- Private service endpoints where practical.
- Authenticated service-to-service communication.
- Managed certificates and key rotation.
- Egress restrictions and destination allowlists.
- Administrative access through controlled management paths.
- Hardened base images and minimal runtime privileges.
- Configuration drift detection.
- Infrastructure-as-code review.
- Resource quotas and denial-of-service protections.

Network location alone must not be treated as sufficient trust.

## 9. API and application defence

Apply the detailed API security specification and require:
- Strong authentication and resource-level authorisation.
- Input validation and output encoding.
- Schema validation and strict content-type handling.
- Rate limits, quotas and abuse controls.
- Request size and complexity limits.
- Replay protection for sensitive operations.
- Idempotency for retryable state changes.
- Safe error responses without secret leakage.
- CORS and browser security policy review where applicable.
- Protection against injection, broken access control and server-side request forgery.
- Secure file upload, parsing and download handling.
- API inventory, ownership and version lifecycle.

Security testing should include business-logic abuse, not only generic vulnerability scanning.

## 10. Data protection and cryptographic controls

Classify information before defining controls. At minimum, distinguish public, internal, confidential, restricted and security-sensitive information, with domain-specific extensions where required.

Controls:
- Encrypt network traffic using approved configurations.
- Encrypt stored sensitive data and backups.
- Use managed key services or hardware-backed protection where justified.
- Separate key administration from application data access.
- Rotate and revoke keys under documented procedures.
- Restrict secrets to authorised workloads.
- Prevent secrets and sensitive payloads from entering prompts, telemetry or source control.
- Apply retention, deletion, correction and legal-hold rules.
- Protect exports and downstream transfers.
- Review cryptographic algorithms and protocol configurations over time.

Encryption does not replace access control, lawful processing or data minimisation.

## 11. AI model and agent security

AI components introduce risks including prompt injection, tool misuse, data exfiltration, model supply-chain compromise, unsafe autonomy, insecure memory and misleading output.

Required controls:
- Treat external content, retrieved documents and tool responses as untrusted data.
- Separate instructions from retrieved content and enforce policy outside the model.
- Use explicit tool allowlists and per-tool authorisation.
- Apply least privilege to agents and model-serving workloads.
- Require human approval for high-impact or irreversible actions.
- Enforce spending, rate, scope and execution limits.
- Validate structured model outputs before downstream use.
- Sandbox code execution and file processing.
- Restrict network access and egress from agent sandboxes.
- Prevent secrets from being placed in model context.
- Apply memory access, retention and deletion governance.
- Record model, version, prompt/configuration, tool calls and policy decisions as appropriate.
- Evaluate adversarial robustness and unsafe-action rates before release.

An AI-generated recommendation is not an authorisation. A model must not bypass a policy engine or directly obtain unrestricted credentials.

## 12. Agent execution and tool-use controls

Every agent execution should be associated with:
- Agent identity and version.
- Tenant and initiating principal.
- Declared task and permitted scope.
- Tool and capability allowlist.
- Data access permissions.
- Execution budget and timeout.
- Risk classification.
- Approval requirements.
- Audit and correlation identifiers.

High-risk tool actions should use a proposal → policy validation → human approval → constrained execution → independent result verification pattern.

The execution environment should:
- Use ephemeral or resettable workspaces where practical.
- Restrict filesystem and process privileges.
- Limit network destinations.
- Apply CPU, memory, time and output quotas.
- Separate untrusted code from control-plane services.
- Prevent agents from altering their own permissions or audit records.
- Terminate and revoke execution contexts when policy requires.

## 13. Edge, device and partner integration security

For edge nodes, devices and partner connectors:
- Register a unique device or workload identity.
- Authenticate before accepting data.
- Validate firmware/software and configuration posture where technically available.
- Use secure provisioning and revocation.
- Encrypt data in transit and at rest.
- Buffer only permitted data during offline operation.
- Enforce expiry of cached credentials and policies.
- Protect local storage and physical interfaces proportionately to risk.
- Validate synchronised events for replay, duplication and stale policy.
- Isolate partner integration environments.
- Review data-sharing rights and operator authorisation.

AXIS should use read-only integration by default for mobility telemetry. Any write-capable integration needs a separate safety and security assessment and explicit owner approval. Safety-critical control networks remain outside this platform architecture.

## 14. Software supply-chain and build security

Apply the AXIS software supply-chain security specification. Minimum controls:
- Approved source repositories and protected branches.
- Peer review for material changes.
- Dependency pinning and vulnerability monitoring.
- Licence and provenance review.
- Software Bill of Materials for release artefacts where applicable.
- Secret scanning and static analysis.
- Reproducible or verifiable build processes where feasible.
- Protected CI/CD identities and short-lived deployment credentials.
- Signed artefacts and verified deployment provenance where supported.
- Separation of build, test and production credentials.
- Controlled release approvals and rollback.
- Vulnerability disclosure and remediation processes.

Do not add dependencies, datasets, models or code with unclear rights or incompatible licence conditions.

## 15. Security monitoring and detection architecture

Central security monitoring should ingest carefully selected events from:
- Identity and authentication systems.
- API gateways and application services.
- Cloud and infrastructure control planes.
- Database and storage audit sources.
- Network and endpoint security tools.
- CI/CD and software supply-chain systems.
- AI runtime, agent and tool execution systems.
- Edge and integration gateways.
- Administrative and privileged-access systems.

Detection use cases should include:
- Credential stuffing and abnormal login patterns.
- Privilege escalation and unusual administrative activity.
- Cross-tenant access attempts.
- Unusual data export or exfiltration patterns.
- Suspicious API enumeration and abuse.
- Unexpected service-to-service communication.
- Malicious or anomalous file uploads.
- Agent policy violations and unusual tool invocation.
- Secret exposure and key misuse.
- Unusual configuration or deployment changes.
- Log tampering or loss of critical telemetry.

Detection rules require tuning, ownership, test cases and false-positive review. Automated containment must be proportionate, reversible where possible and approved for the relevant risk tier.

## 16. Security operations and incident response

Establish a security operations function appropriate to service scale. It may be internally operated or provided by a qualified external service under a controlled agreement.

Core capabilities:
- Alert triage and escalation.
- Incident classification and severity.
- Investigation and evidence preservation.
- Containment and credential revocation.
- Eradication and recovery coordination.
- Legal, privacy and contractual notification assessment.
- Stakeholder communications.
- Post-incident review and corrective action tracking.

### 16.1 Incident lifecycle

1. Prepare: maintain owners, playbooks, contacts and tested tools.
2. Detect: identify suspicious activity and validate signals.
3. Triage: determine scope, severity and affected assets.
4. Contain: limit harm without destroying essential evidence.
5. Eradicate: remove persistence and remediate root causes.
6. Recover: restore services from trusted states.
7. Learn: document root cause, impact, decisions and improvements.

### 16.2 Priority playbooks

Create and test playbooks for:
- Suspected account compromise.
- Global credential reset abuse or failure.
- Cross-tenant data exposure.
- Privileged account misuse.
- API abuse or denial of service.
- Cloud control-plane compromise.
- Data exfiltration.
- Ransomware or destructive malware.
- Supply-chain or dependency compromise.
- AI agent prompt injection or unauthorised tool action.
- Edge node compromise.
- Signing key or certificate compromise.
- Loss or tampering of audit telemetry.

Each playbook must define decision authority, escalation contacts, evidence handling, communication requirements and recovery validation.

## 17. Resilience, backup and recovery

Security and availability depend on recoverability. Define:
- Service-specific recovery time and recovery point objectives.
- Encrypted backups with separated access controls.
- Immutable or offline backup protections where justified.
- Regular restoration exercises.
- Database point-in-time recovery where supported.
- Key and credential recovery procedures.
- Infrastructure redeployment from reviewed definitions.
- Dependency and third-party outage procedures.
- Regional failure and data-residency constraints.
- Customer communication and degraded-service modes.

A backup is not considered reliable until restoration has been tested. Recovery objectives must be agreed per service and validated through exercises.

## 18. Vulnerability and configuration management

Maintain an inventory of assets, services, dependencies, endpoints and owners.

Process:
- Identify vulnerabilities from approved scanning, advisories and supplier notices.
- Assess exploitability, exposure, impact and business context.
- Prioritise remediation using a documented risk method.
- Apply mitigations and patches through controlled change.
- Verify fixes with appropriate tests.
- Record exceptions, owners and expiry dates.
- Escalate overdue critical risks.
- Retire unsupported components.

Scanning and testing must be authorised, rate-limited where needed and designed to avoid disrupting operational systems.

## 19. Security assurance and testing

A layered assurance programme should include:
- Secure design and threat-model review.
- Static and dynamic application security testing.
- Dependency and container scanning.
- Infrastructure and cloud configuration review.
- API authorisation and business-logic testing.
- Tenant-isolation negative tests.
- AI and agent red-team exercises in authorised environments.
- Penetration testing by qualified testers under written scope.
- Incident response tabletop exercises.
- Backup restoration tests.
- Independent review of high-risk controls.

Test results must identify scope, environment, date, versions, findings, limitations and remediation status. A scan with no findings is not proof of security.

## 20. Security metrics and reporting

Potential metrics include:
- MFA and privileged-access coverage.
- Percentage of services with named owners and threat models.
- Critical vulnerability age and remediation time.
- Secrets detected in repositories or build artefacts.
- Cross-tenant negative-test pass rate.
- Mean time to detect and respond, with definitions.
- Incident recurrence and corrective-action closure.
- Backup restoration success and recovery exercise results.
- Agent policy-violation rate and high-risk action approval coverage.
- Unsupported dependency and protocol exposure.
- Security logging coverage and telemetry health.

Metrics should not be gamed by suppressing findings or excluding difficult systems. Report coverage and limitations alongside headline values.

## 21. Governance and accountability

Assign named accountable functions for:
- Security architecture and risk acceptance.
- Identity and privileged access.
- Tenant isolation.
- Data protection and privacy.
- AI and agent security.
- Cloud and infrastructure security.
- Secure development and supply chain.
- Security monitoring and incident response.
- Vulnerability management.
- Business continuity and disaster recovery.
- Domain safety boundary review.

Risk acceptance must identify the risk owner, rationale, compensating controls, expiry and review date. Developers must not unilaterally approve their own high-risk exceptions.

## 22. Deployment security gates

A production deployment must not proceed solely because a design document exists. Require, as applicable:
1. Approved architecture and threat model.
2. Data classification and rights review.
3. Tenant isolation and authorisation tests.
4. Secure configuration and secrets review.
5. Dependency and licence review.
6. CI/CD and artefact integrity controls.
7. Security test results and resolved critical findings.
8. Incident response and operational ownership.
9. Backup restoration and recovery evidence.
10. Privacy and domain-specific review.
11. Independent assessment for high-risk services.
12. Formal release approval and rollback plan.

Any exception must be documented, risk-accepted by an accountable owner and time-limited.

## 23. Phased implementation roadmap

| Phase | Proposed work | Exit evidence |
|---|---|---|
| 0 — Security baseline | Inventory assets, data flows, trust boundaries and accountable owners. | Reviewed threat model and risk register. |
| 1 — Identity and isolation | Harden authentication, privileged access and tenant boundaries. | Independent access-control and isolation test results. |
| 2 — Platform hardening | Apply infrastructure, API, data and supply-chain controls. | Configuration, dependency and security test evidence. |
| 3 — AI and edge defence | Harden agent sandboxing, tool permissions and edge integrations. | Adversarial tests and authorised integration review. |
| 4 — Detection and response | Establish monitoring, incident playbooks and escalation. | Tested detection rules and tabletop exercise. |
| 5 — Recovery and assurance | Validate backups, restoration, penetration testing and release gates. | Recovery evidence and independent security assessment. |
| 6 — Continuous improvement | Monitor risk, update controls and repeat tests. | Periodic assurance reports and tracked remediation. |

No delivery date, certification or production status is implied.

## 24. Open decisions

Before implementation scope is frozen, determine:
- Hosting model, cloud providers and deployment regions.
- Security classification and data residency requirements.
- Identity provider and privileged-access design.
- Tenant isolation model and database enforcement.
- Key management and cryptographic configuration.
- Security monitoring ownership and service hours.
- Incident notification obligations and escalation contacts.
- Recovery objectives for each critical service.
- Approved security testing scope and independent assessor.
- Edge device trust and offline policy.
- AI model/provider security requirements.
- Domain-specific safety and operational technology boundaries.
- Risk acceptance authority and release governance.

## 25. Status statement

AXIS-ZT-001 v1.0 is a proposed cybersecurity and zero-trust engineering specification. It does not establish that the described controls, monitoring services, security operations capability, incident playbooks or recovery mechanisms have been implemented, tested or independently assessed. The account-wide global password reset and cross-tenant session invalidation behaviour is an approved product-policy requirement, not a security certification or production approval. All production use remains subject to implementation, threat-led testing, independent security review, operational readiness, rights and privacy assessment, and accountable release approval.
