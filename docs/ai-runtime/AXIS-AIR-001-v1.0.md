# AXIS AI Runtime, Agent Execution & Secure Sandbox Architecture

**Document ID:** AXIS-AIR-001  
**Version:** 1.0  
**Status:** Proposed Engineering Baseline — Subject to Architecture Review, Implementation and Validation  
**Scope:** AXIS Universal Global Mobility Intelligence Infrastructure and AXIS Skills ecosystem  
**Owner:** Axis Ledger Lab Ltd  
**Last updated:** 23 December 2026

---

## 1. Purpose

This specification defines the proposed runtime architecture for executing AXIS AI agents, Skills, model calls, tools and controlled code workloads. It establishes security boundaries between untrusted instructions, models, Skills, tools, platform services, tenant data and external systems.

The objective is to enable useful AI-assisted workflows while preventing a model or Skill from acquiring authority beyond an explicitly approved task. The runtime must support isolation, policy enforcement, provenance, resource limits, auditability, human approval and safe failure.

This document is a design baseline. It does not claim that a particular model provider, agent framework, sandbox technology, runtime engine or inference platform has been selected, deployed, penetration-tested or certified.

## 2. Status and evidence discipline

Distinguish the following states in engineering records and product claims:

- **PROPOSED:** documented design intent.
- **IMPLEMENTED:** code or configuration exists and has been reviewed.
- **TESTED:** a defined test ran against a stated version and environment, with retained results.
- **VERIFIED:** evidence has been assessed against explicit criteria by an authorised reviewer.
- **APPROVED:** an accountable authority has accepted the relevant design, risk or release decision.

A model demonstration, successful prompt, source-code file or architecture document is not evidence of secure isolation or production readiness. Security assurance requires testing of the actual deployed boundary and its failure modes.

## 3. Scope and non-goals

This architecture covers:

- Agent and Skill registration and version selection.
- Model routing and inference access.
- Task-scoped execution contexts.
- Tool discovery, authorisation and invocation.
- Code and document processing isolation.
- Runtime resource and cost controls.
- Prompt-injection and untrusted-content handling.
- Output validation and evidence labelling.
- Human approval and workflow integration.
- Runtime telemetry, audit and incident response.
- Supply-chain and licence/provenance controls.

It does not define the internal training of foundation models, guarantee model correctness, certify a model's safety, or replace domain-specific engineering, legal, safety or regulatory review.

## 4. Core security principles

1. **Models are not trusted authorities:** model output is an untrusted proposal until validated.
2. **Skills are untrusted workloads:** a registered Skill is not automatically trusted for every task.
3. **No ambient authority:** execution receives only the capabilities required for the specific task.
4. **Default deny:** tools, files, network destinations, APIs and tenant resources are denied unless explicitly permitted.
5. **Isolation by design:** untrusted code and content processing run outside core control-plane trust zones.
6. **Human accountability:** high-impact and irreversible actions require the approval policy defined for the operation.
7. **Evidence preservation:** inputs, model/Skill versions, tool calls, decisions and outputs are traceable under privacy controls.
8. **Bounded execution:** time, compute, memory, tokens, concurrency and spend are limited.
9. **Defence in depth:** prompt filtering is not treated as a substitute for permissions, sandboxing or output validation.
10. **Safe uncertainty:** uncertain, conflicting or policy-sensitive results are escalated rather than presented as verified facts.
11. **Supply-chain integrity:** code, models, prompts, dependencies and datasets require provenance and rights review.
12. **Separation of control and data planes:** agent-generated content cannot modify runtime policy or administrative configuration.

## 5. Logical architecture

The proposed runtime comprises these logical components:

1. **Agent/Skill Registry:** approved identity, publisher, version, manifest, risk class and provenance.
2. **Task Intake:** receives an authorised workflow task and validates its scope.
3. **Policy Decision Point:** evaluates identity, tenant, permissions, risk, data classification and approval requirements.
4. **Execution Orchestrator:** creates task-scoped execution contexts and coordinates bounded steps.
5. **Model Gateway:** routes inference requests to approved model providers or self-hosted models.
6. **Tool Broker:** mediates every external tool and platform API invocation.
7. **Sandbox Manager:** creates and destroys isolated execution environments.
8. **Secret Broker:** provides short-lived, narrowly scoped credentials when justified.
9. **Input/Content Guard:** labels untrusted content and applies format, size and policy checks.
10. **Output Validator:** validates structure, permissions, evidence labels and domain constraints.
11. **Human Approval Service:** records action-specific human decisions.
12. **Audit and Evidence Service:** records execution provenance and relevant evidence references.
13. **Telemetry Pipeline:** collects operational and security metrics, traces and redacted logs.

A proposed flow:

`Authorised Workflow Task → Policy Decision → Runtime Context → Model/Skill Execution → Tool Broker → Output Validation → Human Approval (if required) → Workflow Result`

Every transition must preserve task identity, tenant scope, correlation ID and the relevant policy version.

## 6. Trust boundaries

At minimum, distinguish:

- **Control plane:** registries, policy administration, orchestration configuration and deployment systems.
- **Trusted platform services:** identity, policy, workflow, audit and approved data services.
- **Model provider boundary:** external or internal inference endpoint and its data-processing terms.
- **Sandbox boundary:** ephemeral environment for untrusted code or Skill execution.
- **Tool boundary:** brokered access to approved APIs and external services.
- **Tenant data boundary:** tenant-scoped records, documents, telemetry and evidence.
- **External content boundary:** web pages, files, email, documents, tool responses and user-provided material.

Untrusted content must not be able to cross a boundary by changing system prompts, manifest permissions, environment variables, tool definitions, runtime policy or service identity.

## 7. Agent and Skill identity

Every executable agent or Skill must have a stable registry identity and immutable version reference.

The registry record should include:

- Unique Skill or agent ID.
- Display name and purpose.
- Publisher and accountable owner.
- Immutable version and source revision.
- Package digest or equivalent integrity reference.
- Manifest schema version.
- Declared inputs and outputs.
- Requested tools, data scopes and network access.
- Risk classification and domain scope.
- Resource requirements and execution limits.
- Model/provider requirements where applicable.
- Licence, attribution and provenance records.
- Security review status and test evidence.
- Publication, suspension and retirement status.

A Skill must not be able to alter its own publisher, version, digest, permissions, risk class or review status during execution. Registry changes require a separately authenticated and audited administrative process.

## 8. Manifest permissions and capability model

Permissions must be explicit, narrow and task-specific. A manifest declaration is a request for capability, not automatic authorisation.

Possible capability categories:

- Read specific tenant resources.
- Write specific records through a named service operation.
- Invoke a named tool or API operation.
- Read an approved evidence reference.
- Access a defined model endpoint.
- Use a restricted filesystem workspace.
- Access an approved network destination.
- Publish a defined event type.
- Request human approval for a specified action.

Avoid broad permissions such as unrestricted filesystem access, arbitrary shell execution, all-tenant access, unrestricted network access or administrator privileges.

The runtime should issue short-lived capability grants bound to:

- Skill/agent identity and version.
- Execution instance and task ID.
- Authenticated actor and tenant.
- Allowed operation and resource scope.
- Policy decision and expiry.
- Applicable approval reference.

The receiving service must independently validate the grant. A capability token must not be reusable across tenants or unrelated tasks.

## 9. Secure sandbox architecture

Untrusted code execution, document conversion, data parsing and third-party Skill workloads should run in isolated, preferably ephemeral environments.

Sandbox design must evaluate:

- OS-level isolation and kernel attack surface.
- Container hardening or stronger isolation technologies where risk requires.
- Namespace, syscall and capability restrictions.
- Read-only base filesystem and bounded writable workspace.
- CPU, memory, process, file descriptor and disk quotas.
- Network disabled by default.
- Explicit egress proxy or allowlist for permitted destinations.
- No host Docker socket or host control-plane credentials.
- No privileged containers or unnecessary Linux capabilities.
- Secret injection only for the approved task and only when needed.
- Workspace cleanup and secure disposal after execution.
- Image provenance, signature verification and vulnerability scanning.
- Isolation between tenants and concurrent execution instances.

For higher-risk untrusted workloads, evaluate microVMs or equivalent stronger isolation rather than assuming ordinary containers provide a sufficient boundary. The selected mechanism requires threat modelling and escape testing.

Sandbox compromise must not provide direct access to the orchestrator database, broker administration, secret store, cloud metadata credentials, host filesystem or other tenants' resources.

## 10. Filesystem and data access

Each execution receives a dedicated workspace with explicit mount and access rules.

- Use a read-only runtime image.
- Mount only task-required files.
- Separate input, temporary and output directories.
- Prevent path traversal, symlink escape and unsafe archive extraction.
- Enforce file count, size, type and decompression limits.
- Scan or validate uploaded content according to risk.
- Do not mount host paths, source-control credentials or unrelated tenant data.
- Apply retention and deletion to temporary files.
- Record file provenance and content digests where appropriate.
- Prevent output paths from overwriting protected system files.

Sensitive data should be retrieved through an authorised service interface rather than copied wholesale into a Skill workspace. File access must be logged without recording unnecessary file contents.

## 11. Network and egress controls

Network access is disabled by default for sandboxed workloads.

Where external access is approved:

- Route traffic through a controlled egress proxy or equivalent enforcement point.
- Allowlist destinations, ports and protocols.
- Validate DNS resolution and destination addresses.
- Block loopback, link-local, private control-plane and cloud metadata endpoints unless explicitly required and safely mediated.
- Revalidate redirects and resolved destinations to reduce SSRF and DNS-rebinding risk.
- Apply TLS certificate validation.
- Limit response size, duration and redirect count.
- Prevent access to internal service discovery and management endpoints.
- Log destination metadata and policy decisions with privacy-aware redaction.

A model or Skill must not be able to request arbitrary outbound connectivity by embedding a URL in its prompt or output.

## 12. Model gateway and provider routing

All model inference should pass through a governed Model Gateway or equivalent policy boundary.

The gateway should manage:

- Approved provider and model catalogue.
- Model identifier and immutable/versioned deployment reference where available.
- Provider-specific authentication and secret handling.
- Data classification and provider eligibility.
- Request and response size limits.
- Token and spend budgets.
- Timeout, retry and concurrency policy.
- Regional and data-residency constraints.
- Provider outage and fallback policy.
- Model-specific safety configuration.
- Usage telemetry and cost attribution.

Provider routing must not silently send restricted data to an unapproved provider. Fallback to another model requires equivalent data-processing permission, risk approval and task compatibility. If no approved provider is available, fail safely or use an explicitly approved degraded workflow.

Provider terms, retention, training-use settings, subprocessors and data location must be reviewed before production use. Do not claim a provider is compliant or suitable without current contractual and technical evidence.

## 13. Prompt construction and untrusted content

System instructions, developer policy, user input, retrieved content and tool output must remain distinguishable in the execution design.

Controls:

- Treat external documents, web pages, emails, code comments, tool results and retrieved records as untrusted data.
- Do not allow content to rewrite system policy or tool permissions.
- Use explicit delimiters and typed data structures for untrusted content.
- Avoid concatenating secrets or privileged instructions into model-visible text.
- Apply retrieval access controls before content reaches the model.
- Preserve source references and provenance.
- Validate citations and evidence references before presenting them as support.
- Detect or flag suspicious instructions embedded in retrieved content where practical.
- Use allowlisted tools and structured arguments rather than arbitrary model-generated shell commands.
- Re-check policy after model planning and before every side-effecting tool call.

Prompt-injection detection is only a supplementary control. The primary defence is that untrusted content cannot grant itself capabilities.

## 14. Tool broker and action mediation

Models and Skills must not call privileged tools directly. They request actions through a Tool Broker that enforces policy.

For every invocation, validate:

- Caller identity and Skill version.
- Task and workflow instance.
- Tenant and resource ownership.
- Tool name and exact operation.
- Argument schema and input size.
- Capability grant and expiry.
- Rate, cost and concurrency limits.
- Approval requirement and approval validity.
- Idempotency key for side-effecting operations.
- Destination and data classification.

The broker should return only the minimum result needed for the task. Tool output is untrusted and must be validated before reuse.

Separate read-only tools from write-capable tools. High-impact actions such as payments, procurement commitments, identity changes, external communications, safety-related commands or irreversible record changes require explicit policy and human approval as appropriate.

## 15. Human approval and action binding

Approval is required according to the operation's risk classification, domain policy, law, contract and business rules.

An approval must be bound to the exact:

- Actor and tenant.
- Workflow and task.
- Target resource.
- Tool operation and validated arguments.
- Material evidence and input version.
- Amount, limit or scope where applicable.
- Policy version and expiry.

Any material change invalidates the approval or requires re-confirmation. The system must not infer approval from silence, a model statement, previous unrelated approval or a timeout.

AI agents and Skills cannot approve their own high-impact actions or alter the approval policy. Approval records must retain authenticated approver identity, decision, time, rationale where required and evidence presented.

## 16. Output validation and evidential status

Model and Skill outputs are untrusted until validated.

Validation may include:

- Schema and type checking.
- Required field and range checks.
- Referential integrity and resource ownership.
- Policy and permission checks.
- Evidence-reference resolution.
- Source and provenance checks.
- Domain-specific plausibility checks.
- Conflict and uncertainty detection.
- Human review where required.

AXIS output classifications should distinguish:

- **INFORMATIONAL:** descriptive output without a verified conclusion.
- **ESTIMATED:** value derived from assumptions or incomplete evidence.
- **PREDICTIVE:** model-generated forecast with uncertainty.
- **RECOMMENDATION:** suggested action, not an executed or approved action.
- **VERIFIED:** checked against a defined evidence and verification procedure by an authorised process.
- **HUMAN_APPROVED:** explicitly approved by an authorised human for a defined action or decision.
- **BLOCKED:** action or output prevented by policy or validation.

A model, agent or Skill must not self-assign VERIFIED or HUMAN_APPROVED. These statuses require a separate, auditable process and the relevant evidence.

## 17. Resource, time and cost controls

Each execution must have enforceable budgets for:

- Wall-clock duration.
- CPU and memory.
- Process and thread count.
- Filesystem size and file count.
- Network bandwidth and response size.
- Model tokens and inference calls.
- Tool invocation count.
- Concurrent tasks.
- Monetary spend or internal usage credits.

Budgets should be assigned by risk class, tenant plan and task type. Hard limits must be enforced outside the model. A model-generated request to increase its own budget must be denied unless a separate authorised policy permits it.

When a limit is reached, terminate or pause safely, record the reason and preserve recoverable task state without repeating side effects.

## 18. Multi-tenant execution isolation

Tenant context must be validated before runtime creation and revalidated for every data or tool operation.

- Use separate execution contexts and workspaces.
- Prevent shared writable state between tenants.
- Avoid cross-tenant caches unless keys and access policy are demonstrably tenant-safe.
- Bind temporary credentials to one tenant and task.
- Enforce tenant scope in tool broker and data services.
- Prevent task IDs, file paths or resource IDs from being used to infer another tenant's data.
- Clear tenant data and credentials on completion or termination.
- Test concurrent execution and sandbox escape attempts.
- Audit cross-tenant access denials.

Global platform operations require a separately granted platform scope. An omitted tenant identifier must never be interpreted as unrestricted access.

## 19. Agent orchestration and workflow integration

Runtime execution should be initiated and coordinated through the AXIS Workflow Orchestration architecture (AXIS-WORKFLOW-001).

- Each task references a workflow instance and immutable definition version.
- The orchestrator creates task-scoped runtime contexts.
- The runtime returns structured outcomes and evidence references.
- Long-running work reports progress through governed state transitions or events.
- Retries use stable task and idempotency identifiers.
- Cancellation and timeout must terminate or contain the relevant workload.
- Compensation is coordinated by the workflow, not improvised by the model.
- A task must not start a privileged follow-on workflow without authorisation.

Agent-to-agent delegation must be explicit, bounded and attributable. A parent agent cannot transfer more authority than it possesses, and delegated work must retain the originating actor, tenant, task and policy context.

## 20. Seven mobility-domain controls

The runtime may support workflows across:

1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

Each domain must define its own data sensitivity, model suitability, evidence requirements, prohibited actions, escalation thresholds and human approval roles.

For battery and mobility safety use cases, model outputs are decision-support information only unless a separately validated and approved process establishes a different permitted role. AXIS does not replace manufacturer safety controls, protection electronics, certified inspection/testing, operational control systems or qualified human decision-makers. No universal battery or equipment safety threshold should be assumed across chemistries, asset types or operating environments.

## 21. Logging, telemetry and audit

Record the minimum evidence needed to reconstruct an execution:

- Execution ID, task ID and workflow instance.
- Tenant and authenticated actor reference.
- Skill/agent ID, version and package digest.
- Model/provider and deployment version where available.
- Policy and manifest versions.
- Tool calls, validated operation names and outcomes.
- Approval references and state transitions.
- Resource-budget consumption.
- Start, completion, timeout and termination events.
- Output status and evidence references.
- Security denials and sandbox violations.

Do not log secrets, full prompts containing unnecessary sensitive data, unrestricted document contents or raw credentials. Prompt and response retention must follow data classification, purpose limitation and retention policy. Access to detailed execution traces must be restricted and audited.

Security telemetry should detect unusual tool use, repeated permission denials, unexpected egress, resource exhaustion, sandbox escape indicators, policy tampering and abnormal cross-tenant access attempts.

## 22. Supply-chain, model and licence governance

Before a Skill, agent package, runtime image, model, prompt asset, dependency, connector, dataset or external content is used, record its provenance and permitted use.

Requirements:

- Verify publisher and source.
- Pin immutable versions and digests.
- Scan dependencies and runtime images.
- Generate and retain an SBOM where applicable.
- Review vulnerability and update status.
- Record model source, provider terms and usage restrictions.
- Review dataset and content rights, including commercial-use permission.
- Preserve required attribution and notices.
- Honour share-alike and redistribution obligations.
- Record model and Skill evaluation evidence.
- Reassess on material updates or ownership changes.

Public availability is not permission. Do not include or integrate material whose licence or documented permission does not clearly allow the intended use. Exclude unclear material pending written permission.

## 23. Operational controls and incident response

Runbooks should cover sandbox escape suspicion, malicious Skill publication, prompt injection leading to attempted tool misuse, credential exposure, model-provider incident, excessive cost, cross-tenant access, unsafe output, compromised runtime image and data leakage.

For a suspected runtime incident:

1. Identify affected Skill/model versions, tasks, tenants and runtime instances.
2. Stop or isolate affected executions where safe.
3. Revoke relevant capabilities, credentials or registry versions.
4. Preserve audit events, image digests, traces and evidence references.
5. Assess data access, tool side effects and external disclosures.
6. Prevent automatic retry or replay until the outcome is understood.
7. Reconcile external actions and workflow state.
8. Notify security, privacy and domain owners under approved procedures.
9. Rebuild from verified artefacts and rotate affected secrets.
10. Resume only after authorised review and recorded evidence.

Emergency suspension of a Skill or model must be available to authorised operators and must itself be audited.

## 24. Testing and verification

Testing must use synthetic or explicitly authorised data. External code, models, SDKs, connectors, datasets, prompts and content may be used only where the licence or documented permission clearly permits the intended use, including commercial use. Public availability is not permission. Preserve attribution and share-alike obligations; exclude material with unclear rights pending written permission.

Minimum test areas:

- Registry identity, version pinning and digest validation.
- Manifest schema and capability enforcement.
- Sandbox isolation and escape resistance.
- Filesystem path traversal and archive extraction.
- Network egress, SSRF and metadata endpoint blocking.
- Tenant isolation under concurrent workloads.
- Secret injection, expiry, revocation and non-disclosure.
- Tool broker authorisation and argument validation.
- Prompt injection and untrusted tool-output handling.
- Model routing, provider outage and data eligibility.
- Output schema, evidence and status validation.
- Human approval binding and invalidation.
- Token, time, CPU, memory and cost budget enforcement.
- Cancellation, timeout and duplicate execution.
- Agent delegation and privilege non-escalation.
- Audit completeness, redaction and trace propagation.
- Vulnerability scanning, SBOM and image provenance.
- Incident containment and recovery.

Each test must record requirement ID, implementation version, environment, test-data provenance, execution date, result, evidence reference, defect severity and reviewer. A proposed test or unexecuted test suite is not a passing result.

## 25. Acceptance criteria

A controlled implementation pilot may be considered only when evidence demonstrates that:

1. Agent and Skill identities are immutable, attributable and version-pinned.
2. Manifest permissions are validated and enforced as task-scoped capabilities.
3. Untrusted workloads run in an isolated execution boundary.
4. Sandbox filesystem and network access are default-deny and tested.
5. Runtime secrets are short-lived, scoped and excluded from logs.
6. Model access is mediated through an approved gateway and data policy.
7. Every tool invocation is brokered, authorised and audited.
8. High-impact actions are protected by action-bound human approval where required.
9. Model and Skill outputs cannot self-assign verified or approved status.
10. Tenant isolation is tested under concurrent execution and failure conditions.
11. Resource and cost limits are enforced outside the model.
12. Prompt injection cannot grant additional permissions or bypass tool policy.
13. Runtime cancellation, timeout and incident containment are tested.
14. Model, Skill, dependency and dataset provenance/licensing are documented.
15. Observability, evidence retention and incident runbooks are exercised.
16. Critical and high-severity defects are resolved or formally risk-accepted by an authorised owner.

These criteria do not constitute independent security assurance, model certification, regulatory certification or blanket production approval across all AXIS domains.

## 26. Open architecture decisions

The following require separate ADRs before implementation choices are treated as approved:

- Agent orchestration framework and runtime interface.
- Sandbox technology and isolation level by risk class.
- Model gateway and approved provider catalogue.
- Capability token format and lifecycle.
- Tool broker protocol and policy engine.
- Runtime image and artefact signing process.
- Prompt and execution trace retention.
- Model evaluation and release criteria.
- Tenant isolation topology and execution placement.
- Resource and cost budgets by task class.
- Human approval matrix for high-impact operations.
- Emergency Skill/model suspension authority.

## 27. Related AXIS specifications

This document should be implemented consistently with:

- AXIS Master Implementation Blueprint.
- AXIS Universal Skill Manifest Schema.
- AXIS OpenAPI Contract.
- AXIS Security Architecture & Threat Model.
- AXIS API Security & Zero-Trust Specification.
- AXIS Data Architecture & Database Security Specification.
- AXIS Data Governance, Privacy & Information Security Policy.
- AXIS Software Supply Chain Security & SBOM Framework.
- AXIS Event-Driven Architecture & Messaging Security Specification.
- AXIS Workflow Orchestration & Distributed Transactions Specification.
- AXIS API Gateway, Service Mesh & Microservices Communication Architecture.
- AXIS CI/CD Pipeline Engineering Specification.
- AXIS Observability, Monitoring & Incident Response Architecture.
- AXIS Architecture Decision Records & Technical Change Governance.
- AXIS Phase 1 Acceptance Criteria and Automated Test Strategy.

---

**Document end — AXIS-AIR-001 v1.0**

**Control statement:** This is a proposed engineering baseline. Implementation, testing, independent review, operational readiness and production approval remain separate activities and must be evidenced independently.
