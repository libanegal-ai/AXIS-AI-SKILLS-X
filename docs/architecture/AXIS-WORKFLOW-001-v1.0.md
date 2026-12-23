# AXIS Workflow Orchestration & Distributed Transactions Specification

**Document ID:** AXIS-WORKFLOW-001  
**Version:** 1.0  
**Status:** Proposed Engineering Baseline — Subject to Architecture Review, Implementation and Validation  
**Scope:** AXIS Universal Global Mobility Intelligence Infrastructure and AXIS Skills ecosystem  
**Owner:** Axis Ledger Lab Ltd  
**Last updated:** 23 December 2026

---

## 1. Purpose

This specification defines a governed workflow-orchestration and distributed-transaction model for AXIS. It describes how platform services, domain capabilities, approved AI agents and Skills coordinate multi-step work across service boundaries while preserving security, tenant isolation, traceability, resilience and human accountability.

It establishes workflow lifecycle rules, state management, task dispatch, approval gates, timeout and retry handling, compensating actions, event integration and operational controls. It does not assert that an orchestration engine or workflow runtime has been selected, deployed or validated.

## 2. Status and evidence discipline

This is a proposed engineering baseline. Design documentation is not evidence of implementation, operational effectiveness, certification or production approval.

Use the following evidence states consistently:

- **PROPOSED:** design intent only.
- **IMPLEMENTED:** code/configuration exists and has been reviewed.
- **TESTED:** a named test ran against a stated version and environment, with retained results.
- **VERIFIED:** evidence has been assessed against explicit criteria by an authorised reviewer.
- **APPROVED:** the accountable authority has formally accepted the relevant release or risk decision.

No workflow may be represented as production-ready solely because its definition exists or a happy-path demonstration succeeds.

## 3. Design principles

1. **Explicit state:** every long-running workflow has a durable, queryable state and version.
2. **Bounded authority:** an orchestrator coordinates work; it does not inherit every permission held by its participants.
3. **Tenant-first execution:** tenant and actor context are validated at initiation and re-authorised at each protected action.
4. **Human accountability:** high-impact, safety-relevant, financial, compliance and irreversible actions require the defined human approval or domain authority.
5. **Idempotent commands:** retries must not create duplicate business effects.
6. **Compensate, do not pretend to roll back:** distributed side effects are handled using explicit compensating actions where true rollback is unavailable.
7. **Event integration:** state transitions publish governed events through the event architecture.
8. **Time-bounded execution:** deadlines, timeouts, cancellation and escalation are explicit.
9. **Evidence-led decisions:** workflow decisions retain the relevant inputs, versions, approvals and outcome references.
10. **Safe failure:** uncertain outcomes pause or escalate rather than silently continue.
11. **Separation of duties:** workflow authors, approvers, operators and auditors have appropriately separated permissions.
12. **Portable definitions:** workflow contracts should avoid unnecessary dependence on one vendor-specific runtime.

## 4. Scope and workflow categories

The framework supports candidate workflow classes:

- Identity, account and tenant lifecycle.
- Skill registration, review, publication and retirement.
- Skill execution and tool authorisation.
- Data ingestion, validation and evidence creation.
- Diagnostics, assessment and predictive analysis.
- Maintenance, inspection and service coordination.
- Testing and verification coordination.
- Procurement, marketplace and commercial operations.
- Compliance evidence and review.
- Risk escalation and incident management.
- Reporting, analytics and enterprise integration.

Each workflow must be assigned a risk class, data classification, owner, tenant scope, maximum duration, approval policy, recovery policy and audit requirements before activation.

## 5. Orchestration model and components

The proposed logical components are:

- **Workflow API:** validates initiation, queries status and accepts permitted commands.
- **Workflow definition registry:** stores versioned, reviewed definitions and policy metadata.
- **Orchestrator:** evaluates transitions, schedules tasks and manages workflow state.
- **Task dispatcher:** sends authorised tasks to eligible workers or service adapters.
- **Worker/adapter:** executes one bounded operation using its own service identity.
- **Policy decision point:** evaluates identity, tenant, risk, data and approval rules.
- **Approval service:** records authenticated human decisions.
- **State store:** durably stores workflow instances, versions and task outcomes.
- **Event publisher:** emits state-transition events through the governed event infrastructure.
- **Audit/evidence service:** preserves decision records and references.
- **Operations console:** supports authorised inspection, pause, cancellation and recovery.

The orchestration service must not become a universal privileged service account. Each participant receives only the permissions required for its task.

## 6. Workflow definition contract

Workflow definitions should be declarative, versioned and validated before registration. A definition should include:

- Stable workflow ID and semantic version.
- Name, purpose, owner and domain.
- Risk class and data classification.
- Initiating roles, service identities and tenant scope.
- Input and output schemas.
- Steps, transitions and terminal states.
- Preconditions and policy checks.
- Task identities, allowed worker types and permissions.
- Timeout, retry and escalation rules.
- Human approval requirements and separation-of-duty rules.
- Compensation or recovery strategy for each side-effecting step.
- Evidence and audit requirements.
- Definition expiry, deprecation and migration policy.

A candidate JSON structure:

```json
{
  "workflow_id": "axis.mobility.assessment",
  "version": "1.0.0",
  "owner": "mobility-domain-owner",
  "risk_class": "HIGH",
  "tenant_scope": "TENANT_BOUND",
  "input_schema": "registry://schemas/assessment-input/1.0.0",
  "steps": [
    {
      "id": "validate_request",
      "kind": "SERVICE_TASK",
      "actor": "assessment-intake-service",
      "timeout_seconds": 30,
      "retry_policy": "bounded-transient"
    },
    {
      "id": "human_review",
      "kind": "HUMAN_APPROVAL",
      "policy": "domain-review-policy"
    }
  ],
  "terminal_states": ["COMPLETED", "REJECTED", "CANCELLED", "FAILED"]
}
```

This is illustrative, not a production-ready executable definition. Production definitions require a formal schema, registry validation and security review.

## 7. Workflow lifecycle and state machine

The common lifecycle should include:

- **DRAFT:** being authored; cannot be initiated by normal users.
- **VALIDATED:** schema and policy checks passed for the definition.
- **PUBLISHED:** approved definition available for authorised initiation.
- **RUNNING:** workflow instance is processing.
- **WAITING:** awaiting an external result, scheduled condition or human decision.
- **PAUSED:** execution intentionally suspended by an authorised actor or policy.
- **COMPENSATING:** recovery actions are being performed after a partial failure or cancellation.
- **COMPLETED:** all required steps and postconditions succeeded.
- **REJECTED:** an authorised decision declined the requested operation.
- **CANCELLED:** execution was stopped under an allowed cancellation policy.
- **FAILED:** execution ended unsuccessfully and no automatic recovery remains.
- **EXPIRED:** a defined deadline elapsed and policy determined the terminal outcome.

State transitions must be explicit and guarded. A workflow must not move directly from a terminal state back to RUNNING. Reopening requires a new instance or a separately governed remediation workflow.

Each instance should have a monotonically increasing state version. Updates use optimistic concurrency or an equivalent compare-and-set mechanism to prevent concurrent workers from overwriting state.

## 8. Workflow instance identity and context

Each instance must have:

- Globally unique workflow instance ID.
- Workflow definition ID and immutable version.
- Tenant ID and validated tenant scope where applicable.
- Initiating actor and authenticated identity context.
- Correlation ID and parent/causation reference.
- Creation, update, deadline and terminal timestamps.
- Current state and state version.
- Current step and attempt counters.
- References to input, output and evidence records.
- Approval and policy decision references.
- Execution environment and relevant software versions.

Avoid storing unnecessary personal or sensitive data in workflow state. Use authorised references to protected records, and re-authorise when resolving them.

## 9. Command and task execution

Commands express requested actions; events record facts that have occurred. Do not treat a command as proof that its requested action succeeded.

Each task must declare:

- Task ID and workflow instance ID.
- Required worker identity and capability.
- Input schema and output schema.
- Tenant and resource scope.
- Required permissions and policy decision.
- Idempotency key.
- Deadline and timeout.
- Retry and failure classification.
- Side-effect classification.
- Compensation or manual recovery procedure.
- Evidence requirements.

Workers must authenticate independently and validate the task's authority, freshness and scope. They must not trust a queue message as sufficient authorisation. The orchestrator records task dispatch, acknowledgement, completion and failure.

## 10. Distributed transactions and Saga pattern

AXIS should prefer local ACID transactions within each service and coordinate multi-service processes using a Saga or equivalent workflow pattern.

A Saga is a sequence of local transactions. Where a later step fails, the workflow invokes explicit compensating actions for earlier side effects when compensation is possible.

Important constraints:

- A compensation is a new business action, not a guaranteed database rollback.
- Compensation may fail and must have its own retry, escalation and audit policy.
- Some actions are irreversible or legally constrained and cannot be compensated automatically.
- Compensation must not erase audit evidence or conceal that the original action occurred.
- A workflow may require human remediation rather than automatic compensation.

For each side-effecting step, document whether it is reversible, compensatable, idempotent, irreversible or requires manual recovery.

## 11. Idempotency and duplicate command handling

Every side-effecting task must use a stable idempotency key scoped to the operation and tenant. The receiving service stores the key and outcome durably for a retention period aligned with the business risk and replay window.

On duplicate requests:

- Return the prior outcome when the request is semantically identical.
- Reject reuse of a key with materially different request content.
- Do not repeat payment, booking, identity, procurement or external-system effects.
- Record duplicate attempts and relevant correlation identifiers.

Idempotency does not replace authorisation, validation or business-state checks.

## 12. Retries, timeouts and back-pressure

Retry only failures classified as transient. Use bounded exponential backoff with jitter, a maximum attempt count and a maximum elapsed time. Do not retry permanent validation, policy or permission failures without a corrected request.

Timeouts must be defined for each step and workflow. A timeout does not prove that a remote side effect did not occur. When the result is uncertain, query the receiving system using a stable operation reference before retrying.

Apply concurrency limits, queue limits and back-pressure to protect dependent systems. Workflows must degrade safely when a service, model provider, external integration or event broker is unavailable.

## 13. Human-in-the-loop approvals

Human approval is mandatory where defined by risk policy, law, contract, domain safety policy or the nature of the action.

Approval records must include:

- Approver's authenticated identity and role.
- Workflow instance, step and exact decision context.
- Decision: approve, reject, request changes or abstain where supported.
- Timestamp and policy version.
- Evidence presented to the approver.
- Reason or rationale where required.
- Separation-of-duty validation.
- Expiry and any conditions attached to the approval.

Approval must be bound to the specific action and material input version. If the action, amount, resource, tenant, risk assessment or material evidence changes, the approval must be invalidated or re-confirmed according to policy.

The workflow must not infer approval from silence, timeout, model output or a previous approval for a different action. AI agents and Skills cannot approve their own high-impact actions.

## 14. AI agents and AXIS Skills integration

AI agents and Skills may propose plans, classify information, prepare evidence or perform bounded tasks only within their declared permissions and execution environment.

Controls:

- Use a registered Skill ID and immutable version for each execution.
- Validate publisher, provenance, licence and supply-chain status.
- Apply a policy decision before granting each tool or data capability.
- Use scoped, short-lived credentials and isolated execution.
- Treat model and Skill output as untrusted input until validated.
- Defend against prompt injection, tool-output injection and malicious task content.
- Enforce time, token, cost, network and resource budgets.
- Require deterministic validation for structured outputs and policy-sensitive fields.
- Record model/provider, prompt-template or policy version where appropriate and lawful.
- Prevent a Skill from changing workflow policy, approval state or its own permissions.
- Route uncertain, high-impact or safety-relevant outputs to qualified human review.

A Skill's output must be labelled according to its evidential status: informational, estimated, predictive, recommendation, verified or human-approved. A Skill cannot self-assign verified or human-approved status.

The 16 planned Skills roles/interfaces must each receive an explicit capability matrix. The number of roles does not imply that every Skill can access every workflow or domain.

## 15. Seven mobility-domain workflow controls

Workflow definitions must be domain-aware for:

1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

Each domain owner must define applicable operating context, evidence quality, escalation rules, qualified approver roles, prohibited automated actions and external-system constraints.

For battery, vehicle, aircraft, vessel, railway or equipment health workflows, AXIS remains an intelligence and coordination layer. It does not replace manufacturer safety systems, protection electronics, certified testing or inspection, operational control systems or qualified decision-makers. No universal threshold should be applied across different chemistries, asset classes or operating environments.

A risk alert may initiate a governed escalation workflow; it must not automatically issue an unsafe operational command.

## 16. Security and tenant isolation

- Authenticate every initiating user, service and worker.
- Authorise workflow initiation, query, task execution, approval, pause, cancellation and replay separately.
- Bind each workflow to a validated tenant context.
- Enforce resource-level tenant checks at every service boundary.
- Do not rely solely on the orchestrator's initial authorisation.
- Prevent cross-tenant task injection and identifier substitution.
- Encrypt state and evidence according to classification.
- Protect secrets in an approved secret manager; never store credentials in workflow definitions or task payloads.
- Apply least privilege to workflow registry, state store, queues and administrative interfaces.
- Record and alert on privilege changes, unauthorised transitions and cross-tenant access attempts.
- Separate development, test and production workflow definitions and identities.

Platform-wide workflows require an explicit platform scope and narrowly defined authority. An absent tenant ID must never be interpreted as permission for global access.

## 17. Event-driven integration

Workflow state transitions should publish events through the AXIS Event-Driven Architecture and Messaging Security specification (AXIS-EVENT-001).

Examples include:

- `workflow.instance.created.v1`
- `workflow.instance.state.changed.v1`
- `workflow.task.dispatched.v1`
- `workflow.task.completed.v1`
- `workflow.approval.requested.v1`
- `workflow.approval.decided.v1`
- `workflow.compensation.started.v1`
- `workflow.instance.failed.v1`

These are candidate event names only. Their schemas, ownership, tenant scope and consumer permissions must be registered and approved.

Use a transactional outbox to publish state changes reliably and an inbox or idempotent consumer pattern to process incoming events. Event delivery must not be mistaken for completion of the underlying workflow action.

## 18. Versioning and migration

Workflow definitions are immutable after publication. Changes create a new version with documented compatibility and migration rules.

For active instances:

- Pin each instance to its original definition version.
- Do not silently reinterpret an in-progress instance using a new definition.
- Define explicit migration plans for long-running instances.
- Validate migration preconditions and preserve previous state and evidence.
- Require approval for migrations affecting risk, permissions, tenant boundaries or external side effects.
- Support controlled rollback of the definition registry, without pretending that completed external actions can be undone.

Retire old versions only after active instances, retention and audit obligations are resolved.

## 19. Observability and audit

Measure and retain, according to policy:

- Workflow initiation and completion rates.
- State duration and step latency.
- Waiting workflows and overdue approvals.
- Task queue depth and worker saturation.
- Retry and compensation rates.
- Failed, expired and cancelled instances.
- External dependency errors and uncertain outcomes.
- Duplicate command and idempotency conflicts.
- Policy denials and tenant-scope violations.
- AI/Skill execution failures, cost and budget exhaustion.

Propagate trace context and correlation identifiers across service and event boundaries. Avoid personal data or secrets in metric labels and log messages.

Audit records should capture definition publication, workflow initiation, state transitions, task dispatch, policy decisions, approval decisions, privileged intervention, replay, migration and terminal outcome. Protect audit records against unauthorised alteration.

## 20. Operational controls and incident response

Operational runbooks should cover stuck workflows, worker outages, queue backlogs, repeated retries, failed compensation, uncertain external outcomes, approval delays, credential compromise, cross-tenant access and workflow-definition defects.

During a suspected incident:

1. Identify affected workflow definitions, versions and instances.
2. Pause or constrain affected execution paths where safe and authorised.
3. Prevent further unsafe or duplicate external side effects.
4. Preserve state, events, logs and approval evidence.
5. Revoke compromised credentials or worker permissions.
6. Assess affected tenants, resources and downstream systems.
7. Reconcile external-system state before retrying uncertain operations.
8. Use approved manual remediation or compensation procedures.
9. Record the incident, decision authority and recovery evidence.
10. Resume only after an authorised risk review.

A global pause must be a separately protected emergency capability with clear scope, authorisation, audit and recovery procedures.

## 21. Reliability, recovery and continuity

Define recovery objectives by workflow class and business impact; this specification does not prescribe universal RTO or RPO values.

The implementation should address:

- Durable workflow state and transactional updates.
- State-store backup and restore.
- Queue and event replay coordination.
- Worker restart and lease expiry.
- Orchestrator failover and duplicate scheduler execution.
- External dependency outages and rate limits.
- Regional failure and data-residency constraints.
- Recovery of pending approvals and expired credentials.
- Reconciliation of uncertain external side effects.
- Safe handling of partially completed compensation.

Recovery tests must demonstrate that state transitions remain consistent and that a restored workflow does not repeat irreversible actions.

## 22. Testing and verification

Testing must use synthetic or explicitly authorised data. External code, SDKs, connectors, datasets, schemas and content may be used only when their licence or documented permission clearly allows the intended use, including commercial use. Public availability is not permission. Preserve attribution and share-alike obligations; exclude material with unclear rights pending written permission.

Minimum test areas:

- Definition schema and policy validation.
- Lifecycle state transition and concurrency controls.
- Tenant isolation and cross-tenant negative tests.
- Authentication and least-privilege task execution.
- Duplicate commands and idempotency-key conflicts.
- Timeout with uncertain remote side effects.
- Retry bounds, back-pressure and worker failure.
- Saga compensation success and compensation failure.
- Human approval, expiry and separation of duties.
- Approval invalidation when material inputs change.
- Skill identity, version, permission and sandbox enforcement.
- Prompt injection and untrusted tool-output handling.
- Event outbox/inbox consistency and replay.
- Workflow migration and active-instance version pinning.
- Audit completeness and trace propagation.
- Backup restoration and disaster recovery.
- Domain-specific safety escalation and human oversight.

Each test record must identify the requirement, code/configuration version, environment, synthetic-data provenance, execution date, result, evidence reference, defect severity and reviewer. A planned test is not a test result.

## 23. Acceptance criteria

A controlled implementation pilot may be considered only when evidence demonstrates that:

1. Workflow definitions are versioned, schema-validated and owned.
2. Workflow state transitions are durable and concurrency-safe.
3. Tenant scope is validated at initiation and re-authorised at each protected action.
4. Workers have separate, least-privilege identities.
5. Side-effecting tasks are idempotent or have a documented duplicate-prevention strategy.
6. Timeout and uncertain-outcome handling is tested.
7. Saga compensation and manual remediation paths are defined and tested.
8. Human approvals are authenticated, action-bound and auditable.
9. AI/Skill outputs cannot bypass policy or approve their own high-impact actions.
10. Event publication and consumption are reliable and contract-tested.
11. Active workflow instances are pinned to immutable definition versions.
12. Observability, incident runbooks and emergency pause controls are exercised.
13. Backup restoration and recovery objectives are tested.
14. Domain safety constraints and escalation policies are approved by competent owners.
15. External components and materials have documented licence and provenance approval.
16. Critical and high-severity defects are resolved or formally risk-accepted by an authorised owner.

These criteria do not constitute regulatory certification, independent security assurance or blanket production approval across all AXIS domains.

## 24. Open architecture decisions

The following require separate Architecture Decision Records before implementation choices are treated as approved:

- Orchestration engine and hosting model.
- Workflow definition language and registry implementation.
- State-store technology and concurrency strategy.
- Worker scheduling, leasing and execution isolation.
- Human approval service and identity integration.
- Saga persistence and compensation conventions.
- Workflow-level RTO/RPO and service-level objectives.
- Global emergency pause authority and scope.
- Workflow migration policy for long-running instances.
- Domain-specific risk classes and approval matrices.

## 25. Related specifications

This document must be read with:

- AXIS Master Implementation Blueprint.
- AXIS Universal Skill Manifest Schema.
- AXIS OpenAPI Contract.
- AXIS Security Architecture & Threat Model.
- AXIS API Security & Zero-Trust Specification.
- AXIS Data Architecture & Database Security Specification.
- AXIS Data Governance, Privacy & Information Security Policy.
- AXIS Software Supply Chain Security & SBOM Framework.
- AXIS Event-Driven Architecture & Messaging Security Specification.
- AXIS CI/CD Pipeline Engineering Specification.
- AXIS Observability, Monitoring & Incident Response Architecture.
- AXIS Architecture Decision Records & Technical Change Governance.
- AXIS Phase 1 Acceptance Criteria and Automated Test Strategy.

---

**Document end — AXIS-WORKFLOW-001 v1.0**

**Control statement:** This is a proposed engineering baseline. Implementation, testing, independent review, operational readiness and production approval remain separate activities and must be evidenced independently.
