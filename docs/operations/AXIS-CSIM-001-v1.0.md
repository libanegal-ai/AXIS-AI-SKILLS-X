# AXIS Global Mobility Customer Support, Service Desk, Incident Management & Enterprise SLA Architecture
## Technical Engineering Specification — AXIS-CSIM-001 v1.0

**Status:** Proposed Engineering Baseline — Subject to Implementation, Operational Validation, Security, Legal and Commercial Review  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/operations/AXIS-CSIM-001-v1.0.md`  
**Date:** 23 December 2026

---

## 1. Purpose and scope

This specification defines the proposed AXIS customer support operating model: service desk, support requests, incident response, problem management, customer communications, escalation, knowledge management, service reporting and enterprise service-level agreement (SLA) governance.

It complements the existing Observability and Incident Response Architecture, Enterprise SaaS and Customer Account Management Architecture, Revenue Infrastructure, Procurement and Contract Management Architecture, API Platform, Security and Data Governance specifications. Its distinct focus is the customer-facing support lifecycle and the controlled relationship between operational events, support cases, customer commitments and service reporting.

The design covers AXIS customers and integrations across road and electric mobility, aviation, maritime, railway, heavy equipment, public transport and micromobility. Support processes must recognise domain-specific operational risk and must never present AXIS as a replacement for manufacturer protection systems, statutory emergency response, accredited testing, certified safety systems or qualified professional judgement.

This is a proposed specification, not evidence of a deployed service desk, staffed support team, live monitoring, on-call coverage, contractual SLA or production readiness.

## 2. Objectives

The support capability should:
- Give customers a clear, accessible and accountable route to request assistance.
- Classify and route cases according to impact, urgency, safety, security and contractual scope.
- Distinguish service incidents from questions, requests, complaints, defects and security reports.
- Coordinate technical investigation without exposing one tenant's data to another.
- Provide timely, accurate and approved customer communications.
- Track ownership, response, progress, resolution and customer confirmation.
- Connect service incidents with engineering problem management and corrective action.
- Measure service performance using transparent definitions and reliable timestamps.
- Prevent unsupported SLA, uptime, resolution-time or 24/7 support claims.
- Preserve evidence, privacy, confidentiality and legal retention requirements.

## 3. Service management principles

1. Customer safety and immediate real-world risk take precedence over commercial priority.
2. AXIS support is not an emergency service; urgent physical danger must be referred to the appropriate local emergency service and responsible operator.
3. Support agents must not direct users to disable, bypass or override manufacturer safety systems or protective controls.
4. One authoritative case record must track each support request or incident.
5. Tenant, customer, contract and entitlement scope must be checked before support action.
6. Priority is determined by impact and urgency, not by payment alone.
7. Paid support tiers may change contractual response commitments only where staffed, tested and approved; they cannot suppress safety or security escalation.
8. A response acknowledgement is not a resolution.
9. A workaround is not necessarily a permanent fix.
10. Customer communications must distinguish confirmed facts, hypotheses, estimates and unknowns.
11. Incident closure requires evidence and an accountable decision.
12. Support access is least-privilege, time-bound, audited and purpose-limited.
13. Customer data is used only for authorised support purposes.
14. Post-incident learning focuses on prevention and systemic improvement, not blame.

## 4. Service catalogue and support channels

Potential support channels:
- Customer portal and authenticated case submission
- Support email address after domain and mailbox deployment
- In-product help and issue reporting
- API developer support channel
- Enterprise account support contact
- Security vulnerability disclosure channel
- Service status page
- Scheduled technical onboarding and service reviews

Channels are proposed; no address, portal, response coverage or status page is claimed to be live.

### 4.1 Request categories

- Account access and identity
- Tenant, membership and permissions
- Billing, subscription and invoice
- API, SDK and integration
- AI Skill or agent execution
- Data ingestion, quality and export
- Battery and mobility intelligence output
- Digital passport and evidence
- Marketplace and provider workflow
- Security and suspected compromise
- Privacy and data rights
- Defect, performance and availability
- Feature request and product feedback
- Complaint, dispute or contractual query

### 4.2 Request types

| Type | Definition | Typical handling |
|---|---|---|
| Incident | Unplanned interruption or degradation | Restore service and investigate |
| Service request | Standard user request | Fulfil through approved workflow |
| Question | Request for information | Knowledge base or specialist response |
| Problem | Underlying cause of one or more incidents | Root-cause and prevention work |
| Change | Controlled modification | Change governance |
| Security report | Suspected vulnerability or compromise | Restricted security workflow |
| Privacy request | Data subject or customer data-rights request | Privacy/legal process |
| Complaint | Expression of dissatisfaction | Complaint and escalation procedure |

## 5. Customer and case identity

Each case must have a stable unique case ID and capture, where applicable:
- Customer and tenant references
- Requester identity and verified contact route
- Authorised customer contact status
- Subscription and support entitlement reference
- Product, service and environment
- Affected API, Skill, workflow or asset reference
- Mobility domain and operational context
- Case type, category and initial severity
- Time first observed and time reported
- Customer impact and affected scope
- Reproduction steps and relevant diagnostic references
- Attachments and evidence permissions
- Preferred communication channel
- Confidentiality and data classification

Never treat a caller's possession of a tenant ID, case number or email address as sufficient authority to access account data or request sensitive changes.

## 6. Case lifecycle and state machine

Proposed states:
- NEW
- TRIAGE
- WAITING_FOR_CUSTOMER
- ASSIGNED
- INVESTIGATING
- ESCALATED
- MITIGATION_IN_PROGRESS
- MONITORING
- RESOLVED
- CLOSED
- REOPENED
- CANCELLED

Transitions must be explicit, role-authorised and audited. A case cannot be closed merely because an automated response was sent. Reopening must preserve prior investigation, communications and resolution history.

Each transition records actor, timestamp, reason, previous state, new state and relevant evidence reference. Automated transitions must identify the service identity and rule that triggered them.

## 7. Priority and severity model

Priority is determined by impact and urgency, with additional safety, security and legal escalation overlays.

### 7.1 Impact dimensions

Assess:
- Number and type of affected customers or tenants
- Criticality of affected service
- Extent of functional degradation
- Availability of safe workaround
- Data integrity or confidentiality impact
- Financial or contractual impact
- Potential real-world safety consequences
- Regulatory reporting implications

### 7.2 Severity levels

| Level | General description | Handling principle |
|---|---|---|
| SEV-1 Critical | Broad outage, major security/data event or credible severe safety-related concern | Immediate incident command and executive/security escalation |
| SEV-2 High | Major service degradation or significant customer operation affected | Priority technical response and frequent updates |
| SEV-3 Medium | Partial feature failure or limited customer impact | Managed investigation and planned updates |
| SEV-4 Low | Minor defect, question or low-impact issue | Standard support queue |
| REQUEST | Routine service or information request | Fulfilment workflow |

The severity assigned to a support case is not a safety classification for a vehicle, battery, aircraft, vessel, railway system or other physical asset. AXIS outputs must not be used as a substitute for domain-specific hazard assessment.

### 7.3 Safety and emergency boundary

If a report suggests immediate danger to people or property:
- Tell the customer to follow the responsible operator's and manufacturer's established emergency procedures.
- Refer to the relevant local emergency response and qualified personnel.
- Do not diagnose or direct hazardous physical intervention through an unqualified support channel.
- Preserve the report and escalate to the designated safety/security owner.
- Do not delay emergency action while waiting for AXIS support.

Support personnel must not provide instructions to bypass interlocks, battery protection, vehicle safety controls, aircraft/maritime/rail safety systems or statutory safeguards.

## 8. Response and resolution targets

Targets must be contractually defined, operationally resourced and validated before publication. This specification intentionally does not promise a numeric response or resolution time.

Each published support plan must distinguish:
- Service hours and timezone
- Coverage days and public holidays
- Initial acknowledgement target
- Qualified human response target
- Update frequency during active incidents
- Restoration target, if any
- Resolution target, if any
- Customer dependencies and pause conditions
- Exclusions and third-party dependencies
- Escalation route and service credit rules
- Measurement source and reporting period

A first automated acknowledgement does not count as a qualified human response unless the signed contract explicitly and transparently defines it. A target is not a guarantee unless the executed agreement says so.

## 9. Support tiers and entitlements

Potential commercial support tiers:
- Community / Self-service
- Standard
- Professional
- Business
- Enterprise
- Strategic / Dedicated Support

The tier catalogue may define support channels, service hours, named contacts, technical onboarding, service reviews and response targets. These are proposals, not live offerings.

Entitlements must be checked against the authoritative SaaS subscription and Revenue systems. Billing status or plan tier must never override emergency safety escalation, mandatory security reporting or legally required privacy handling.

Dedicated support or named technical contacts require actual staffing, rota, escalation ownership and operational evidence before sale.

## 10. Triage and assignment

Triage should:
1. Validate requester and tenant context.
2. Confirm case category and contractual scope.
3. Assess impact, urgency and safety/security overlays.
4. Identify affected service, version, environment and dependencies.
5. Check for related incidents, known errors and service notices.
6. Request only necessary diagnostic evidence.
7. Assign an accountable case owner and resolver group.
8. Set the next update expectation.
9. Record initial facts, assumptions and unknowns.

Routing may use product/domain specialists, but automation must not silently lower severity. Low-confidence classification, safety indicators and suspected security events require human review.

## 11. Escalation model

Escalation paths:
- Frontline support to specialist support
- Specialist support to engineering/on-call
- Engineering to incident commander
- Security incidents to security response lead
- Privacy matters to privacy/legal owner
- Safety-related concerns to designated safety owner
- Contractual or service disputes to account/commercial owner
- Executive escalation for material customer or systemic incidents

Escalation records must identify trigger, time, receiving owner, acknowledgement and decision. Customer account managers must not override technical severity or suppress security/safety reporting.

## 12. Major incident management

For a major incident, appoint:
- Incident Commander
- Technical Lead
- Customer Communications Lead
- Security Lead, where applicable
- Safety Lead, where applicable
- Scribe / Timeline Owner

Responsibilities must be clear and compatible with segregation of duties.

Incident workflow:
1. Detect or receive report.
2. Validate scope and declare incident level.
3. Assign incident command and resolver teams.
4. Establish a shared timeline and known-facts record.
5. Contain impact and protect customers/data.
6. Develop and approve mitigation.
7. Communicate verified status and next update.
8. Monitor recovery and regressions.
9. Confirm service restoration with telemetry and relevant checks.
10. Close incident command and initiate post-incident review.

Incident command may coordinate response but cannot authorise unsafe physical operations or bypass independent security/legal controls.

## 13. Customer communications

Communications should be:
- Timely relative to the validated plan
- Accurate and transparent about uncertainty
- Consistent across portal, email and status page
- Tenant-aware and confidentiality-safe
- Approved by the designated communications owner
- Updated when facts materially change

An incident notice should state:
- What is affected and what is not known
- When the issue was first observed, if confirmed
- Customer impact and scope
- Workaround, only if safe and validated
- Actions underway
- Any customer action required
- Next update time or update trigger
- Resolution and follow-up reference

Do not disclose another customer's identity, data, incident details or security posture. Do not speculate about root cause before evidence supports it.

## 14. Service status and customer advisories

A proposed status page may report:
- Service availability
- API performance and errors
- Authentication and account services
- Marketplace and billing services
- Data ingestion and event processing
- Scheduled maintenance
- Active incidents and historical advisories

Status components must reflect measured service boundaries and validated telemetry. A green status indicator must not imply that every customer integration or physical mobility asset is safe or operational.

Maintenance notices should specify affected services, expected customer impact, maintenance window, fallback and contact route. Post-maintenance confirmation requires actual validation.

## 15. Problem management and root-cause analysis

A problem record links related incidents and tracks underlying causes. Root-cause analysis should distinguish:
- Triggering event
- Contributing conditions
- Detection gap
- Containment effectiveness
- Recovery action
- Systemic root cause, where established
- Corrective and preventive actions
- Owner and due date
- Validation evidence

Use methods such as causal analysis or fault-tree analysis where appropriate. Avoid unsupported single-cause conclusions in complex incidents.

A post-incident review should be blameless while preserving accountability for deliberate misconduct or policy violations. Publish customer-facing summaries only after confidentiality, security and legal review.

## 16. Defect, change and release linkage

Support cases that identify product defects should link to:
- Reproducible defect record
- Affected product/version
- Severity and customer impact
- Workaround status
- Fix version and release
- Regression tests
- Customer notification and closure evidence

Changes to production must follow approved change management, security review and rollback controls. Support staff cannot directly patch production or alter customer data outside authorised operational procedures.

## 17. Knowledge management

Knowledge articles may include:
- Account and access guidance
- API and SDK troubleshooting
- Integration configuration
- Skill/agent execution diagnostics
- Data quality explanations
- Marketplace and billing procedures
- Evidence and digital passport workflows
- Security and privacy guidance
- Domain-specific operational boundaries

Each article must have owner, version, approval, scope, review date and retirement status. Safety-related content requires qualified domain review. AI-generated support articles must be verified before publication and linked to authoritative sources.

## 18. AI-assisted support controls

AI may assist with:
- Case summarisation
- Suggested categorisation and routing
- Duplicate detection
- Retrieval of approved knowledge articles
- Draft response generation
- Timeline assembly
- Trend analysis and problem candidate detection

Controls:
- Human approval for customer-facing material in high-impact cases.
- No autonomous account takeover, refund, contract change or security closure.
- No autonomous safety-critical instruction.
- No disclosure of cross-tenant information through retrieval or summarisation.
- Prompt injection and untrusted attachment handling.
- Source citations and uncertainty labels for factual suggestions.
- Audit of model, prompt/version, retrieved sources and human decision where appropriate.
- Customer data must not be used for model training unless separately permitted.

AI suggestions are not proof of root cause, resolution, safety or regulatory compliance.

## 19. Security and vulnerability reporting

Security reports must use a restricted queue with limited access and secure communications. Capture:
- Reporter contact and disclosure preference
- Affected component and version
- Vulnerability description and reproducibility
- Potential impact and exploit conditions
- Evidence and safe handling notes
- Triage owner and severity rationale
- Acknowledgement and remediation milestones
- Disclosure coordination and closure status

Do not request unnecessary exploit details or encourage testing against systems without authorisation. Apply coordinated vulnerability disclosure and legal review. Suspected active compromise triggers the security incident process, not an ordinary support queue.

## 20. Privacy and sensitive data handling

Support teams should collect the minimum information necessary. Do not request passwords, private keys, full payment card details, recovery tokens or unnecessary identity documents.

Controls:
- Data classification and purpose limitation
- Tenant-scoped access
- Redaction of logs and attachments
- Secure upload and malware scanning
- Retention and deletion schedule
- Legal hold handling
- Restricted export and download
- Customer notification and approval for support access where appropriate
- Data processing and cross-border review
- Incident escalation for suspected personal-data breach

Support access to customer systems must be approved, time-limited and logged. Customer-provided data or third-party material may be used only where the relevant rights and permissions allow the intended support purpose.

## 21. Support tooling and integrations

Proposed integrations:
- Identity and tenant registry
- SaaS subscription and entitlement service
- Revenue and invoice references
- Observability, alerting and incident systems
- Engineering issue tracker and change management
- Knowledge base
- Customer portal and notification service
- Status page
- API gateway and developer portal
- Trust and evidence registries

Integration events must use stable case/incident IDs, schema versioning, idempotency, correlation IDs and least-privilege service identities. Do not copy full customer datasets into support tooling where a scoped reference is sufficient.

## 22. Service-level measurement and reporting

Potential measures:
- Time to acknowledge
- Time to qualified human response
- Time to triage
- Time to mitigation
- Time to restore
- Time to resolve
- Reopen rate
- First-contact resolution rate
- Backlog age
- Incident recurrence
- Customer satisfaction
- SLA attainment
- Knowledge article usefulness

Every metric requires a published definition, clock start/stop rules, business calendar, exclusions, data source and reporting window. Report median and percentile distributions where meaningful; avoid presenting averages alone when they obscure severe delays.

SLA attainment must be calculated from contractually agreed definitions. Excluded time and customer-waiting periods must be recorded transparently. Metrics must not be manipulated by premature closure, splitting cases or reclassifying incidents.

## 23. Enterprise SLA structure

A signed SLA schedule may define:
- Covered services and environments
- Service hours and availability measurement
- Severity definitions and response targets
- Update cadence and escalation
- Planned maintenance treatment
- Customer dependencies and responsibilities
- Third-party dependency treatment
- Service credits and claim windows
- Measurement and reporting method
- Force majeure and exclusions, as legally reviewed
- Term, review and change process

Availability and response commitments must be based on measured architecture, operational staffing, support rota, supplier contracts and tested recovery. No numeric uptime, 24/7 coverage, guaranteed restoration or service credit is promised by this specification.

## 24. Customer feedback and complaints

Capture feedback separately from incident severity. Support:
- Customer satisfaction survey
- Complaint registration
- Service review
- Escalation to account owner
- Corrective action
- Complaint response and appeal
- Closure confirmation

Survey participation must be voluntary where required, and customer feedback must not be used to penalise support staff through simplistic metrics. Complaints involving safety, security, privacy, discrimination or contractual disputes must be routed to appropriate accountable owners.

## 25. Business continuity and support resilience

The support operating model should define:
- Primary and backup support ownership
- Contact-channel continuity
- Incident command substitution
- Secure access during outage
- Customer communication fallback
- Knowledge and runbook availability
- Supplier dependency and escalation
- Staff training and access recertification
- Recovery objectives and exercises
- Support backlog recovery after major incidents

Coverage must not be advertised until personnel, rota, tooling, escalation and continuity arrangements are operationally validated.

## 26. Data model and event catalogue

Suggested records:
- support_cases
- case_comments
- case_attachments
- case_assignments
- case_state_transitions
- case_sla_clocks
- incident_records
- incident_roles
- incident_timeline_events
- customer_notifications
- problem_records
- known_errors
- corrective_actions
- knowledge_articles
- security_reports
- privacy_requests
- customer_complaints
- service_reviews
- sla_definitions
- sla_measurements
- support_access_grants
- audit_events

Proposed events:
- SupportCaseCreated
- CaseTriaged
- CaseAssigned
- CaseEscalated
- CaseCustomerUpdateSent
- IncidentDeclared
- IncidentSeverityChanged
- IncidentMitigated
- ServiceRestored
- IncidentClosed
- ProblemOpened
- CorrectiveActionAssigned
- VulnerabilityReported
- PrivacyRequestReceived
- SLAThresholdApproaching
- SLAClockPaused
- CaseResolved
- CaseReopened

Events require stable IDs, schema versions, UTC timestamps, actor/service identity, customer/tenant scope, correlation ID and causation ID. Do not distribute sensitive case contents through general-purpose event streams.

## 27. Acceptance criteria

These are proposed release gates. A written specification does not demonstrate that any criterion has been implemented or passed.

1. Every support case has a stable unique identifier.
2. Requester identity and tenant authority are validated.
3. Case categories distinguish incidents, requests, problems and security reports.
4. Severity considers impact, urgency and safety/security overlays.
5. Safety-related cases have a defined escalation owner.
6. Customer support is clearly distinguished from emergency response.
7. Support personnel do not advise bypassing protective controls.
8. Case state transitions are authorised and audited.
9. Case assignment identifies an accountable owner.
10. Escalation records receiving owner and acknowledgement.
11. Support entitlements are checked against authoritative subscription records.
12. Paid tier does not suppress safety or security escalation.
13. Numeric response targets are not published without operational approval.
14. Automated acknowledgement is distinguished from qualified human response.
15. Major incidents have named incident command roles.
16. Incident timelines preserve verified facts and uncertainty.
17. Customer updates are tenant-scoped and approved.
18. Status page components are backed by measured service boundaries.
19. Resolution requires evidence and closure rationale.
20. Reopened cases preserve prior history.
21. Related incidents can be linked to a problem record.
22. Root-cause conclusions are evidence-based.
23. Corrective actions have owners and due dates.
24. Knowledge articles have version, owner and review date.
25. AI-generated customer responses receive required human review.
26. AI support retrieval enforces tenant isolation.
27. Security reports use a restricted workflow.
28. Privacy requests are routed to accountable privacy owners.
29. Support tooling does not request or store passwords or private keys.
30. Support access grants are time-limited and audited.
31. Attachments are scanned and access-controlled.
32. SLA clocks use documented start, pause and stop rules.
33. SLA reporting uses authoritative timestamps and contract definitions.
34. Service credits, if offered, are defined in executed agreements.
35. Customer complaints have an escalation and closure path.
36. Support continuity and fallback channels are tested.
37. Support metrics are protected against premature closure manipulation.
38. Data retention and deletion rules are applied to case records.
39. Security, privacy, legal and operational reviews are recorded before launch.
40. Customer-facing support commitments match validated staffing and service capability.

## 28. Delivery roadmap

### Phase A — Operating model
Define support categories, severity matrix, safety/security overlays, ownership, service catalogue, escalation and customer communication policy.

### Phase B — Case management foundation
Implement customer portal intake, case records, assignment, state transitions, tenant scoping, audit and notifications.

### Phase C — Incident and engineering integration
Connect observability, incident command, problem management, engineering defects, change control and status communications.

### Phase D — Enterprise service management
Implement support entitlements, contract-linked SLA clocks, reporting, service reviews, complaints and customer feedback.

### Phase E — Assurance and controlled launch
Validate staffing, runbooks, security, privacy, legal terms, continuity, metrics and customer communications. Pilot with a limited customer group before wider rollout.

No implementation dates, staffing levels or production service commitments are established here.

## 29. Governance and ownership

Accountable owners must be assigned for:
- Support operations
- Incident command
- Engineering escalation
- Security response
- Safety-related escalation
- Privacy and data rights
- Customer communications
- Contract and SLA governance
- Knowledge management
- Service reporting and continuous improvement

The same individual may hold multiple responsibilities only where conflicts and segregation-of-duties risks are assessed and controlled.

## 30. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Support mistaken for emergency response | Clear disclaimers, referral and escalation |
| Paid plan overrides safety priority | Independent safety/security priority overlays |
| Unverified root-cause statement | Evidence labels and technical review |
| Cross-tenant disclosure | Tenant-aware access and retrieval tests |
| False SLA claims | Contract and operational approval gate |
| Premature case closure | Evidence-based closure and reopen process |
| AI hallucinated support advice | Source grounding and human approval |
| Security report exposed | Restricted queue and access audit |
| Sensitive data over-collected | Data minimisation and retention controls |
| Support unavailable during outage | Tested continuity and fallback channels |

## 31. Assurance boundaries and non-goals

This document:
- Does not claim a live service desk, support portal, status page or staffed support team.
- Does not establish 24/7 coverage, numeric response times, uptime or guaranteed resolution.
- Does not constitute a signed SLA, legal advice or regulatory approval.
- Does not certify safety, security, product quality or operational readiness.
- Does not replace emergency response, manufacturer procedures or qualified domain professionals.
- Does not authorise access to customer data without valid authority and purpose.
- Does not establish that integrations or monitoring are deployed.

All third-party tools, datasets, software, standards, documentation and content must have licences or documented permissions appropriate to the intended use, including commercial use where relevant. Public availability is not permission. Where rights are unclear, exclude pending written permission and preserve attribution, share-alike and other applicable obligations.

## 32. Change control

Changes to severity definitions, safety escalation, security reporting, customer data access, support entitlements, SLA measurement, service commitments or incident closure require documented change control.

Material changes require impact analysis, updated runbooks and tests, security/privacy/legal review and approval by accountable owners. Contractual SLA changes must follow the executed agreement's amendment process.

---

**End of specification.**
