# AXIS AI Agent Identity, Trust, Reputation & Capability Registry
## Technical Engineering Specification — AXIS-AITR-001 v1.0

**Status:** Proposed Engineering Baseline — Subject to Architecture Review, Implementation, Testing and Independent Security Validation  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/ai-governance/AXIS-AITR-001-v1.0.md`

---

## 1. Executive purpose

This specification defines a central registry and governance service for identifying AXIS agents, describing their capabilities, controlling permissions, recording trust evidence and evaluating operational performance. It is intended to support the AXIS multi-agent orchestration architecture while ensuring that an agent's identity, capability claims, reputation and authorisation remain distinct concepts.

The registry is a control-plane service. It does not itself prove that an agent is safe, accurate, competent, compliant or suitable for a particular operational decision. Trust indicators are evidence-based, scoped, time-bounded and subject to review.

## 2. Scope

The registry covers:
- Agent identity and immutable version history.
- Ownership, accountability and lifecycle status.
- Capability declarations and capability verification.
- Permissions, scopes and authorisation references.
- Trust evidence, evaluations and reputation indicators.
- Risk classification and eligibility decisions.
- Suspension, revocation, appeal and reinstatement.
- Tenant and organisation boundaries.
- Provenance, software/model/Skill dependencies and licence review.
- APIs, events, audit, monitoring and acceptance criteria.

It complements the AXIS Agent Orchestration specification; it does not replace the orchestrator, policy decision point, Tool Broker, model registry, Skill registry or human approval service.

## 3. Core concepts and separation of concerns

The system must keep these concepts separate:

| Concept | Meaning | Does not establish |
|---|---|---|
| Identity | Which registered agent or version is requesting access | Competence or permission |
| Ownership | Who is accountable for the agent | That owner controls every execution |
| Capability | What task types the agent declares it can perform | That it has been independently validated |
| Evaluation | Results from defined tests or observations | Universal reliability |
| Trust evidence | Traceable evidence supporting a scoped assessment | Automatic authorisation |
| Reputation | A time-bounded summary of eligible evidence | A safety certification |
| Permission | Explicit actions/resources allowed by policy | Permission outside its scope |
| Approval | Human or policy decision for a specific action | Blanket future approval |

No single score may collapse these dimensions into an unrestricted global trust rating.

## 4. Architecture overview

Proposed components:

1. **Agent Identity Registry:** canonical agent IDs and immutable version records.
2. **Capability Registry:** machine-readable task and domain capability declarations.
3. **Evidence Ingestion:** validated evaluation results, incidents, attestations and operational observations.
4. **Trust Assessment Engine:** transparent, versioned rules that calculate scoped trust indicators.
5. **Reputation Service:** presents eligible evidence summaries and their limitations.
6. **Policy Decision Point (PDP):** evaluates whether a specific agent may perform a specific action in context.
7. **Credential/Workload Identity Adapter:** integrates with approved identity infrastructure.
8. **Lifecycle Manager:** approval, activation, suspension, revocation and retirement.
9. **Audit and Event Service:** immutable or tamper-evident decision and change records.
10. **Registry API:** authenticated access for orchestrator, administrators and approved clients.

The registry is authoritative for registered metadata and lifecycle state. Runtime authorisation must be enforced by the PDP and receiving service, not inferred from a registry lookup alone.

## 5. Identity model

Every agent receives a stable, non-reassignable `agent_id`. Each approved release receives an immutable `agent_version_id`.

An identity record includes:
- canonical agent identifier;
- display name and purpose;
- accountable owner and operating organisation;
- creator and submitting principal;
- tenant scope or explicitly approved global scope;
- lifecycle status;
- current and historical version references;
- public metadata and restricted operational metadata;
- creation and update timestamps;
- provenance and source-control references;
- identity assurance method and verification status.

Names and display labels are not identifiers. Renaming an agent must not change its canonical ID. Retired IDs must never be recycled for a different agent.

### 5.1 Identity assurance

Identity assurance may include:
- authenticated owner account;
- verified organisation relationship;
- signed build or release provenance where available;
- workload identity binding;
- controlled credential issuance;
- registry approval and change history.

The assurance level and method must be recorded. Do not label an identity as verified unless the defined checks have actually been completed and evidence retained.

### 5.2 Workload identity

Runtime identities should use short-lived, audience-restricted credentials issued by an approved identity provider. Credentials must be bound to agent ID, version, environment and permitted service audience where technically supported.

Long-lived shared secrets and credentials embedded in prompts, Skill packages, source code or logs are prohibited. Credential rotation and revocation must be operationally tested.

## 6. Agent lifecycle

Proposed lifecycle states:

- `DRAFT`: record is being prepared; no runtime access.
- `SUBMITTED`: submitted for review.
- `UNDER_REVIEW`: identity, ownership, rights and capabilities are being assessed.
- `APPROVED`: governance approval recorded; activation prerequisites may remain.
- `ACTIVE`: eligible for runtime consideration subject to per-action policy.
- `RESTRICTED`: limited capabilities or scopes; restrictions enforced at runtime.
- `SUSPENDED`: no new tasks; in-flight work contained under incident policy.
- `REVOKED`: credentials and authorisations invalidated.
- `RETIRED`: permanently withdrawn from new execution.

Transitions must be explicit, authorised and audited. Emergency suspension must be available to designated security operators. Reinstatement requires a recorded review and must not silently restore expired permissions.

## 7. Capability model

Capabilities describe bounded functions, not broad marketing claims. Each capability record should include:
- capability ID and version;
- plain-language purpose;
- task taxonomy and supported operations;
- input and output schema references;
- supported mobility domain(s);
- required data classifications;
- declared limitations and exclusions;
- model, prompt, Skill and tool dependencies;
- resource requirements;
- risk tier and human oversight requirements;
- evaluation profile and evidence references;
- capability owner and review date.

Capability declarations are initially **unverified claims**. A capability may move through declared, under-evaluation, evaluated, conditionally-approved, approved, restricted or withdrawn states. Evaluation must identify the exact version, environment, dataset rights and test conditions.

Do not infer that an agent can operate across all seven mobility domains because it has been evaluated in one domain.

## 8. Capability taxonomy and domain profiles

The registry should support a controlled taxonomy such as:
- data ingestion and quality assessment;
- identity and provenance analysis;
- diagnostic orchestration;
- condition and health assessment;
- prediction and forecasting;
- safety escalation;
- compliance monitoring;
- evidence management;
- testing workflow coordination;
- marketplace operations;
- enterprise integration;
- lifecycle intelligence;
- customer support;
- reporting and analytics;
- AI governance and audit.

Domain profiles are separately governed for:
1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

Each profile specifies permitted use cases, prohibited actions, data requirements, domain-specific risk controls, required human roles and evaluation criteria. A capability approved for one profile must not be assumed approved for another.

## 9. Permission and authorisation model

The registry stores permission grants and policy references; it does not bypass runtime authorisation.

Permission dimensions should include:
- subject: agent ID and immutable version;
- tenant and organisation;
- resource type and resource identifier;
- action or operation;
- purpose of processing;
- data classification;
- environment;
- time window and expiry;
- risk tier;
- required approval and constraints.

Use deny-by-default policy. Permissions must be narrow, explicit and revocable. A capability declaration is not a permission grant. An agent's own message or output cannot grant permissions.

### 9.1 Authorisation decision

For each action, the PDP evaluates:
1. authenticated agent identity and version;
2. lifecycle and credential status;
3. tenant and organisation context;
4. requested capability and resource;
5. user, workflow and service authority;
6. purpose and data classification;
7. current risk policy;
8. evaluation and trust evidence freshness, if required;
9. budget, rate and runtime constraints;
10. mandatory human approval.

The decision returns allow, deny or require-approval, with policy version, reason code, constraints and expiry. Downstream services must enforce the decision and reject stale or mismatched authorisation.

## 10. Trust evidence framework

Trust assessments must be derived from explicit evidence categories, for example:
- identity and ownership checks;
- software/build provenance;
- licence and rights review;
- capability evaluation results;
- security assessment findings;
- operational reliability observations;
- incident and defect records;
- human review outcomes;
- model and dependency change history;
- data quality and evidence provenance.

Every evidence item requires source, subject/version, collection method, timestamp, scope, reviewer or issuing system, integrity reference, limitations and expiry/review date.

Evidence must be classified as asserted, system-observed, independently tested, human-reviewed or externally attested. The issuing party and independence must be visible. Self-attestation must not be presented as independent verification.

## 11. Trust assessment engine

The Trust Assessment Engine produces scoped assessments, not a universal badge.

An assessment record should contain:
- subject agent and exact version;
- capability and domain scope;
- assessment policy and algorithm version;
- included evidence IDs;
- excluded evidence and reason;
- evaluation window;
- result dimensions;
- confidence or evidence sufficiency statement;
- limitations and unresolved risks;
- reviewer/approver;
- issue and expiry dates.

Possible dimensions include identity assurance, capability evidence, security posture, operational reliability, evidence quality and governance completeness. Dimensions should remain separately visible.

A weighted composite may be used for triage only if its methodology is published, validated and accompanied by component scores and uncertainty. It must never override mandatory controls, hard policy denials or domain safety gates.

## 12. Reputation model

Reputation summarises eligible, attributable operational evidence. It must:
- be version-specific and scope-specific;
- distinguish verified observations from user-submitted feedback;
- account for sample size and observation period;
- disclose missing or stale data;
- prevent duplicate, coordinated or manipulated submissions;
- avoid treating task volume as quality;
- avoid unfairly penalising agents for policy denials or appropriate escalation;
- support correction and appeal;
- expire or decay according to a documented, validated policy.

Do not publish rankings that imply safety or competence without a defined evaluation basis. Reputation must not be bought, sold or altered in exchange for payment. Commercial listing status must not influence trust outcomes.

## 13. Evaluation and evidence ingestion

Evidence ingestion must validate:
- authenticated submitter and source authority;
- agent/version/capability references;
- schema and integrity;
- test methodology and environment;
- dataset provenance and usage rights;
- test sample size and limitations;
- duplicate or conflicting evidence;
- timestamps and expiry;
- reviewer independence and conflicts of interest.

Benchmark results must identify model, prompt, Skill, tool and dependency versions. A material change to any of these may invalidate prior evaluation and trigger re-evaluation.

Only synthetic, internally authorised or properly licensed data may be used for evaluation. Public availability is not permission for commercial use. Attribution, share-alike and other licence conditions must be recorded and met.

## 14. Risk classification and eligibility

Risk classification is determined by intended use, impact, data sensitivity, autonomy, reversibility and domain hazards—not by an agent's self-description.

The policy engine should support configurable risk tiers and mandatory controls. Examples:
- low impact, read-only informational tasks;
- bounded internal workflow assistance;
- external communication or reversible operational changes;
- high-impact, safety-related or difficult-to-reverse actions.

The exact taxonomy and thresholds require formal governance approval. High-risk tasks require stronger evidence, tighter permissions and human oversight. No reputation score can waive a mandatory approval.

## 15. Suspension, revocation and incident response

Triggers may include:
- suspected credential compromise;
- malicious or anomalous behaviour;
- unauthorised data access;
- critical evaluation regression;
- unresolved high-severity vulnerability;
- licence or provenance concern;
- owner or organisation status change;
- repeated policy violations;
- material model, prompt, Skill or dependency change.

Response actions may include restricting capabilities, suspending new tasks, cancelling workflows, revoking credentials, quarantining versions, preserving evidence and notifying accountable owners.

Suspension and revocation events must propagate to orchestrators, Tool Brokers and relevant services. Define maximum propagation time and test it. In-flight work must be cancelled, paused or safely completed according to the incident runbook.

## 16. Appeals, corrections and governance review

Owners may request correction of inaccurate metadata or challenge an assessment. Appeals must:
- identify the disputed record and grounds;
- preserve the original record and decision;
- be reviewed by an authorised person not solely responsible for the original decision where practicable;
- record evidence considered and outcome;
- never automatically reactivate a suspended agent.

The registry must support correction without erasing audit history. Personal data and operational records remain subject to applicable retention and deletion requirements.

## 17. Tenant isolation and data governance

Tenant-owned agents, evidence, evaluations, reputation records and permissions must be isolated. Global or shared agents require an explicit governance model and must not inherit access to tenant resources.

Controls include:
- tenant-scoped queries and database policies;
- object-level authorisation on every API;
- separate tenant context derived from authenticated claims;
- tenant-scoped caches, queues and object storage;
- audit of cross-tenant administrative access;
- privacy-minimised evidence and telemetry;
- retention and deletion schedules;
- controlled export and data-subject request handling where applicable.

A tenant ID supplied by an agent in a payload is not trusted context.

## 18. Data model (logical)

Suggested entities:
- `agents`
- `agent_versions`
- `agent_owners`
- `agent_workload_identities`
- `capability_definitions`
- `agent_capabilities`
- `capability_evaluations`
- `permission_grants`
- `trust_evidence`
- `trust_assessments`
- `reputation_observations`
- `risk_profiles`
- `agent_lifecycle_events`
- `agent_suspensions`
- `credential_revocations`
- `appeals_and_corrections`
- `provenance_records`
- `licence_reviews`
- `audit_events`

Use immutable version references, foreign-key integrity, tenant scoping and retention metadata. Sensitive evidence payloads should be stored separately with controlled references and encryption.

## 19. API design (proposed)

Example endpoints:
- `POST /v1/agents` — create draft identity.
- `GET /v1/agents/{agent_id}` — retrieve authorised identity metadata.
- `POST /v1/agents/{agent_id}/versions` — submit immutable version.
- `POST /v1/agents/{agent_id}/submit` — submit for review.
- `POST /v1/agents/{agent_id}/approve` — record approval.
- `POST /v1/agents/{agent_id}/suspend` — suspend under authorised control.
- `POST /v1/agents/{agent_id}/revoke` — revoke identity/credentials.
- `GET /v1/agents/{agent_id}/capabilities` — list scoped capabilities.
- `POST /v1/capability-evaluations` — register evaluation evidence.
- `POST /v1/trust-evidence` — submit evidence.
- `GET /v1/agents/{agent_id}/trust-assessments` — retrieve authorised assessments.
- `POST /v1/authorisation/decisions` — request contextual policy decision.
- `POST /v1/agents/{agent_id}/appeals` — submit correction or appeal.

All endpoints require authentication, object-level authorisation, schema validation, tenant isolation, rate limiting, audit and idempotency for state-changing operations. API contracts must define error codes, pagination and concurrency semantics.

## 20. Events and integrations

Proposed events:
- `agent.registered`
- `agent.version.submitted`
- `agent.approved`
- `agent.activated`
- `agent.restricted`
- `agent.suspended`
- `agent.revoked`
- `capability.declared`
- `capability.evaluated`
- `trust.evidence.added`
- `trust.assessment.updated`
- `permission.granted`
- `permission.revoked`
- `credential.revoked`

Events must be versioned, authenticated, tenant-scoped, idempotently consumed and published through a transactional outbox or equivalent reliable pattern. Consumers must not treat event delivery alone as proof of current authorisation; sensitive actions require a fresh policy decision.

Integrations include the AXIS orchestrator, Skill registry/runtime, model registry, Tool Broker, identity service, audit service, security monitoring and human approval service.

## 21. Security controls

Minimum design requirements:
- short-lived workload credentials and revocation;
- signed or integrity-protected registry changes;
- strict role separation for submission, approval and administration;
- MFA for privileged human actions;
- deny-by-default API and data access;
- tenant isolation at application and database layers;
- immutable agent versions and controlled release provenance;
- replay protection and idempotency;
- secrets excluded from agent metadata and model context;
- tamper-evident audit records;
- rate limits and abuse detection;
- dependency, model, Skill and licence review;
- backup, restore and disaster recovery tests.

Administrative break-glass access must be time-limited, justified, alerted and independently reviewed.

## 22. Observability and service objectives

Monitor:
- registry availability and API latency;
- registration and approval queue age;
- stale or expired identity credentials;
- policy allow/deny/approval outcomes;
- capability evaluation freshness;
- trust evidence completeness and age;
- suspension/revocation propagation latency;
- anomalous reputation submissions;
- cross-tenant access denials;
- audit event delivery and integrity failures.

Service objectives and alert thresholds must be set after workload and risk analysis. Do not publish availability or performance commitments until measured and approved.

## 23. Verification and test strategy

Required tests:
1. Stable identity, immutable versions and non-reuse of retired IDs.
2. Lifecycle transition authorisation and invalid-transition rejection.
3. Workload identity binding, expiry, rotation and revocation.
4. Capability schema validation and version-specific evaluation.
5. PDP decisions across tenant, purpose, resource and risk dimensions.
6. Deny-by-default and stale-decision rejection.
7. Evidence provenance, integrity, duplication and conflict handling.
8. Trust assessment reproducibility and algorithm versioning.
9. Reputation manipulation, sample-size and appeal scenarios.
10. Suspension/revocation propagation to orchestrator and Tool Broker.
11. Tenant isolation for all registry entities and evidence objects.
12. Privileged administration, MFA and separation-of-duties tests.
13. Event replay, duplicate delivery and out-of-order handling.
14. Data retention, correction, deletion and export tests.
15. Security testing, including IDOR, injection, privilege escalation and credential leakage.
16. Rights/licence review for every external evaluation source and dependency.

Tests must use synthetic, internally authorised or properly licensed materials. Test execution and results must be stored as evidence; this specification does not mean the tests have passed.

## 24. Acceptance criteria

- [ ] Every agent has a stable canonical ID and immutable version.
- [ ] Ownership and accountable operator are recorded.
- [ ] Lifecycle transitions are authorised and audited.
- [ ] Runtime identity is bound to approved agent/version context.
- [ ] Credentials are short-lived, scoped, rotated and revocable.
- [ ] Capability declarations are distinct from evaluated capabilities.
- [ ] Capability approvals are version-, task- and domain-specific.
- [ ] Permission grants are narrow, scoped and time-bounded.
- [ ] Runtime actions require current PDP decisions.
- [ ] Trust evidence has provenance, scope, integrity and expiry.
- [ ] Trust dimensions remain visible; no unsupported universal score is presented.
- [ ] Reputation is evidence-based, manipulaton-resistant and appealable.
- [ ] Commercial payments cannot buy trust or alter evaluation outcomes.
- [ ] Suspension/revocation propagates within approved operational objectives.
- [ ] Tenant isolation is tested across metadata, evidence, events and caches.
- [ ] Audit records support investigation and change reconstruction.
- [ ] Rights and licence conditions are documented and respected.
- [ ] Security, privacy and domain-owner reviews are completed.
- [ ] Independent release approval is recorded before production use.

## 25. Implementation sequence

**Stage 1 — Identity foundation:** canonical IDs, ownership, versioning, lifecycle and registry API.

**Stage 2 — Capability governance:** capability taxonomy, manifests, domain profiles and evaluation references.

**Stage 3 — Permission integration:** workload identity, PDP integration, scoped grants and revocation.

**Stage 4 — Evidence and trust:** evidence ingestion, trust assessment methodology, reputation controls and appeals.

**Stage 5 — Operational assurance:** event propagation, monitoring, security testing, backup/recovery and independent review.

**Stage 6 — Controlled adoption:** onboard agents by risk tier and domain after documented acceptance.

Do not activate agent capabilities solely because a registry record exists. Each stage requires implementation evidence and sign-off.

## 26. Open decisions

Before implementation, formally decide:
- canonical agent identity and workload identity provider;
- global versus tenant-owned agent governance;
- capability taxonomy and versioning rules;
- risk tiers and domain approval authorities;
- evidence grades and trust assessment methodology;
- reputation publication and privacy rules;
- suspension propagation objectives;
- credential lifetime and revocation service levels;
- retention periods and appeal process;
- registry database and event infrastructure;
- external attestations accepted and their assurance limits.

## 27. Final status statement

This document defines a proposed AXIS Agent Identity, Trust, Reputation and Capability Registry baseline. It does not establish that the registry, identity provider, policy engine, evidence ingestion, trust scoring, reputation service, APIs or integrations have been implemented, tested or independently assessed. All production use remains conditional on approved design decisions, implementation, rights and licence review, security/privacy assessment, domain governance, acceptance evidence and formal release authorisation.
