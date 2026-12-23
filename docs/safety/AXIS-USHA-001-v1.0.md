# AXIS Global Mobility Universal Safety Intelligence, Hazard Detection, Risk Assessment & Safety Assurance Architecture

**Document ID:** AXIS-USHA-001  
**Version:** 1.0  
**Status:** Proposed Engineering Architecture — Subject to Domain Safety, Legal, Technical, Security and Independent Assurance Review  
**Platform:** AXIS Universal Global Mobility Intelligence Infrastructure  
**Domains:** Road/electric mobility, aviation, maritime, railway, heavy equipment, public transport and micromobility

## 1. Executive summary

This document defines a proposed cross-domain architecture for safety intelligence within AXIS. It describes how authorised data, hazard reports, condition observations, diagnostic signals, operational context, inspection findings and incident evidence may be organised to support hazard detection, risk assessment, safety escalation and assurance evidence management.

AXIS is an intelligence, evidence and workflow layer. It is not a safety-critical control system and must not replace manufacturer protections, emergency systems, certified safety functions, statutory processes, safety management systems, qualified engineering judgement or competent authorities. It must not issue unauthorised commands to vehicles, aircraft, vessels, trains, batteries or machinery.

The platform must distinguish a detected signal from a hazard hypothesis, a validated hazard, a risk assessment, a mitigation decision and a formally accepted safety case. AI outputs are advisory unless an independently governed domain process explicitly establishes another permitted use. No universal risk score or safety threshold is appropriate for all mobility domains.

## 2. Purpose and objectives

The proposed capability aims to:
- Establish a governed hazard and safety-event information model.
- Detect and correlate potentially safety-relevant signals from authorised sources.
- Support structured hazard identification and analysis.
- Record risk assessments, assumptions, controls and residual risks.
- Route alerts to accountable human authorities.
- Track mitigation actions and evidence of completion.
- Maintain traceability from source observation to decision and outcome.
- Support safety assurance evidence packages and review workflows.
- Integrate with existing AXIS asset health, diagnostics, predictive maintenance, testing and evidence services.
- Provide domain-specific controls across seven mobility domains.

Potential outcome measures include alert quality, escalation timeliness, hazard-review completeness, mitigation-action closure, evidence traceability and recurrence analysis. Metrics and targets must be defined and validated by domain owners. This document makes no claim of reduced incidents, improved safety outcomes or regulatory compliance.

## 3. Scope and non-goals

### In scope
- Hazard taxonomy and hazard register.
- Safety signal ingestion and correlation.
- Hazard hypotheses and validation workflow.
- Risk assessment record structure.
- Control and mitigation registry.
- Safety escalation and notification workflow.
- Safety action tracking and verification evidence.
- Safety assurance evidence mapping.
- Human authority, approvals and audit.
- AI safety intelligence governance.
- Seven mobility-domain overlays.

### Out of scope
- Replacing a domain safety management system or safety case process.
- Replacing BMS, vehicle, aircraft, vessel, railway or machinery protective controls.
- Direct safety-critical actuation or automatic asset shutdown.
- Issuing legal, statutory, airworthiness, seaworthiness or rail-safety determinations.
- Certifying equipment, operators, maintainers or organisations.
- Declaring an asset safe because no alert has been generated.
- Treating AI scores as proof of hazard severity or risk acceptability.
- Applying one universal risk matrix, threshold or safety target across domains.
- Claiming that AXIS is certified, independently assured or operationally deployed.

## 4. Core safety principles

1. **Safety authority remains external:** designated operators, manufacturers, engineering authorities and competent persons retain their legal and operational responsibilities.
2. **Advisory by default:** AXIS outputs inform human review and do not actuate safety functions.
3. **No protection bypass:** existing interlocks, alarms, emergency stops and protective controls remain authoritative.
4. **Evidence before classification:** a signal is not automatically a confirmed hazard.
5. **Context-specific risk:** assessment method and acceptance criteria are defined by the applicable domain authority.
6. **Uncertainty is explicit:** missing, stale, conflicting or out-of-scope evidence is visible.
7. **Escalate conservatively:** credible urgent concerns follow the operator's established emergency procedure.
8. **Traceability:** retain source, time, transformation, reviewer, decision and outcome.
9. **Independent challenge:** high-consequence safety claims require review independent of the model author or operational requester.
10. **No false assurance:** absence of a detected event is not evidence of absence of risk.
11. **Controlled AI:** model versions, intended uses, limitations and approvals are governed.
12. **Rights-cleared evidence:** safety data, standards, manuals and technical content require permission for intended use.

## 5. Safety intelligence capability architecture

Proposed logical capabilities:
1. Safety source and interface registry.
2. Hazard taxonomy and knowledge model.
3. Safety signal ingestion and normalisation.
4. Data quality and provenance validation.
5. Event correlation and context enrichment.
6. Hazard hypothesis detection.
7. Hazard validation and triage workflow.
8. Domain-specific risk assessment records.
9. Safety control and mitigation registry.
10. Escalation and notification orchestration.
11. Safety action tracking.
12. Verification and effectiveness review.
13. Safety assurance evidence repository.
14. Human approval and authority registry.
15. AI governance and model evaluation.
16. Audit, reporting and lessons-learned services.

These are logical capabilities. They may reuse existing AXIS platform services and do not imply implementation.

## 6. Safety terminology and information classes

AXIS should preserve distinctions between:
- **Observation:** a recorded measurement, report or event.
- **Signal:** an observation that meets a defined detection rule.
- **Anomaly:** a deviation from an expected or configured baseline.
- **Hazard hypothesis:** a possible condition with potential to cause harm.
- **Validated hazard:** a hazard accepted through an authorised review process.
- **Risk assessment:** a documented evaluation under a named method.
- **Safety control:** a measure intended to prevent, detect or mitigate a hazard.
- **Mitigation action:** a specific assigned task to implement or improve a control.
- **Residual risk:** risk remaining after specified controls, assessed by an authorised method.
- **Safety assurance evidence:** records supporting a bounded safety claim.
- **Safety acceptance:** a formal decision by the designated authority under the applicable process.

AI must not silently promote an observation or hypothesis into a validated hazard or accepted safety conclusion.

## 7. Hazard taxonomy and registry

Each hazard record should include, where applicable:
- Stable hazard ID and revision.
- Domain, asset class and operational context.
- Hazard description and potential harm.
- Source observations and evidence references.
- Initiating conditions and contributing factors.
- Potential consequences.
- Affected people, assets or environment categories.
- Existing controls and their owner.
- Required additional actions.
- Risk method and assessment revision.
- Assumptions, exclusions and uncertainty.
- Responsible authority and reviewer.
- Status, review date and closure rationale.

Taxonomy terms must be governed and mapped to authoritative domain vocabularies where licensed. Preserve original source terms alongside any normalised label.

## 8. Safety signal ingestion and source governance

Potential sources include:
- Authorised device and sensor telemetry.
- BMS and vehicle diagnostic outputs.
- Telematics and fleet event records.
- Inspection and test findings.
- Maintenance defects and work orders.
- Operator or technician reports.
- Incident and near-miss records.
- Environmental and operating context.
- Approved manufacturer or authority notices.
- Safety management and operational reports.

For each source, document owner, interface, access authority, licence, permitted purpose, data quality, retention, update frequency and known limitations. Publicly accessible information is not automatically authorised for commercial ingestion, redistribution or model training. Where rights or access authority are unclear, exclude the source until written permission is obtained.

## 9. Signal quality, validation and provenance

Before safety analytics, validate:
- Source identity and authenticity.
- Asset and component association.
- Timestamp and clock quality.
- Measurement units and schema.
- Sensor status and calibration metadata where available.
- Freshness and missing-data intervals.
- Duplicate, delayed and out-of-order events.
- Firmware and connector compatibility.
- Transformation lineage.
- Contradictory or corroborating evidence.

A data-quality failure must not be interpreted as a normal or safe condition. AXIS should represent states such as UNKNOWN, STALE, INVALID, CONFLICTING, UNVERIFIED and INSUFFICIENT_EVIDENCE explicitly.

## 10. Hazard detection and event correlation

Detection may combine:
- Deterministic rules based on authorised source specifications.
- Statistical anomaly detection.
- Temporal pattern detection.
- Cross-sensor consistency checks.
- Diagnostic event correlation.
- Repeated defect and incident pattern analysis.
- AI-assisted text classification of authorised reports.
- Domain-approved knowledge relationships.

Every detection rule or model must have an owner, version, scope, inputs, intended use, evaluation evidence and known limitations. Correlation is not proof of causation. A model-generated hazard hypothesis must identify the evidence and uncertainty that led to it.

## 11. Hazard hypothesis and validation workflow

Suggested workflow:
1. Receive signal, report or observation.
2. Validate source, asset identity and data quality.
3. Check whether the event is within the detector's approved scope.
4. Generate or classify a hazard hypothesis.
5. Attach supporting and contradictory evidence.
6. Determine whether immediate escalation criteria may apply.
7. Route to the designated human authority.
8. Record validation, rejection or request for more evidence.
9. If validated, create or update the hazard register.
10. Assign risk assessment and control review.
11. Track actions and verification.
12. Close only with authorised rationale and evidence.

The workflow must preserve unresolved and disputed states. A reviewer must be able to reject an AI hypothesis, record an alternative interpretation and request independent assessment.

## 12. Risk assessment framework

AXIS may store and orchestrate risk assessments using methods selected by the relevant domain authority. Each assessment must identify:
- Method name, version and owner.
- Assessment scope and operating context.
- Hazard and consequence definitions.
- Likelihood and severity basis where applicable.
- Exposure and assumptions.
- Existing controls and their evidence.
- Initial and residual assessment.
- Uncertainty and confidence limitations.
- Acceptance criteria and approving authority.
- Review date and change triggers.

Do not hard-code a single risk matrix for all mobility domains. Risk categories, scales and acceptance criteria must be configured and approved by the relevant authority. A numeric score without a defined method and context is not a defensible risk assessment.

## 13. Risk acceptance and escalation boundaries

AXIS may identify that a configured escalation condition appears to be met and route the information to a responsible person. It must not independently accept risk, waive a mandatory control, authorise continued operation or release an asset.

Escalation rules must:
- Be sourced from an approved operator or domain procedure.
- Identify responsible role and backup route.
- Define urgency and acknowledgement expectations.
- Preserve the original signal and context.
- Record notification, acknowledgement and disposition.
- Support escalation failure and unavailable-contact handling.
- Avoid inventing emergency instructions.

If a signal indicates a possible immediate danger, the interface should direct the user to follow the applicable local emergency and operator procedures. AXIS must not delay established emergency action while waiting for AI analysis.

## 14. Safety controls and mitigation registry

A control record may include:
- Control ID, description and type.
- Hazard(s) addressed.
- Preventive, detective or mitigative purpose.
- Responsible owner and implementing organisation.
- Applicability and operational constraints.
- Required competence and approval.
- Evidence of implementation.
- Verification method and result.
- Monitoring and maintenance requirements.
- Failure modes and dependencies.
- Review and expiry conditions.

AXIS can track a control and its evidence; it cannot assume the control is effective merely because a record exists. Control effectiveness requires suitable verification by competent people.

## 15. Safety action management

Safety actions may include inspection, engineering review, procedure update, training, maintenance, data correction or further testing. Each action should have:
- Unique action ID.
- Linked hazard and control.
- Description and expected outcome.
- Accountable owner and responsible assignee.
- Priority set under approved governance.
- Due date and dependencies.
- Required competence and approvals.
- Evidence required for completion.
- Verification and effectiveness review.
- Status, overdue reason and closure authority.

An action marked complete is not automatically verified effective. Separate implementation completion from independent verification and effectiveness review.

## 16. Safety assurance evidence and claims

An assurance evidence package should link:
- A precisely worded safety claim.
- Claim scope, context and exclusions.
- Supporting argument or rationale.
- Hazard and risk records.
- Controls and their owners.
- Verification and validation records.
- Test, inspection and maintenance evidence.
- Assumptions and dependencies.
- Open issues, deviations and residual risks.
- Evidence provenance, revision and reviewer.
- Acceptance authority and decision.

Evidence should be relevant, sufficient, authentic, current and traceable. AXIS may organise evidence and identify gaps; it must not label a claim assured or certified without a valid independent assurance process and authorised decision.

## 17. AI safety intelligence governance

AI may assist with:
- Classifying authorised incident narratives.
- Detecting recurring signal patterns.
- Summarising evidence for human review.
- Identifying missing safety-case evidence.
- Suggesting possible hazard relationships.
- Prioritising review queues under approved rules.

Controls:
- Define intended use and prohibited use.
- Evaluate false negatives as well as false positives.
- Test on representative, rights-cleared data.
- Preserve model and prompt versions.
- Detect out-of-distribution inputs.
- Require human validation for hazard status and risk decisions.
- Prevent models from changing control settings or operational state.
- Monitor drift, alert volume and reviewer overrides.
- Provide rollback and model suspension.
- Record AI involvement in every relevant decision record.

AI-generated summaries must not omit material caveats, dissenting evidence or unresolved hazards. Human reviewers must be able to inspect source evidence.

## 18. Safety event and incident management

AXIS may link incident and near-miss records to hazards, assets, controls and actions. Records should distinguish reported, alleged, observed, investigated and confirmed facts.

Required governance:
- Restrict access to sensitive incident data.
- Preserve original records and amendments.
- Record investigation status and responsible authority.
- Avoid unsupported causal conclusions.
- Preserve confidentiality and lawful reporting restrictions.
- Link corrective and preventive actions.
- Support lessons learned without exposing protected information.
- Prevent model training or secondary use without documented authority.

AXIS is not a substitute for statutory occurrence reporting or an operator's formal incident investigation process.

## 19. Domain-specific safety overlays

### Road and electric mobility
Support authorised vehicle and battery hazard signals, diagnostic evidence and fleet safety review. Manufacturer protection electronics, BMS limits, vehicle controls, roadworthiness requirements and emergency procedures remain authoritative. AXIS must not command charging, propulsion, braking or isolation actions.

### Aviation
Support approved maintenance and safety information workflows only. AXIS must remain outside flight-control and unauthorised avionics command paths. It does not determine airworthiness, approve maintenance release or replace an operator's safety management system or competent aviation authority.

### Maritime
Support authorised vessel and equipment hazard evidence. AXIS does not replace bridge procedures, emergency response, statutory surveys, class requirements, vessel safety management or navigation and propulsion controls.

### Railway
Support authorised infrastructure and rolling-stock condition signals. AXIS must not interface as a command path to signalling, interlocking, train protection or train control. Railway safety authorities and approved procedures retain authority.

### Heavy equipment
Support authorised machine condition, operator reports and inspection evidence. AXIS must not bypass guarding, interlocks, emergency stops, load limits or manufacturer safety controls.

### Public transport
Support fleet, station and infrastructure safety evidence while protecting passenger and staff information. AXIS does not autonomously dispatch, stop or control vehicles or infrastructure.

### Micromobility
Support authorised battery, vehicle and fleet hazard reporting. Minimise rider location and personal data. Do not infer safe status from a disconnected device or missing telemetry.

## 20. Human authority, roles and separation of duties

Potential roles:
- Safety governance owner.
- Domain safety authority.
- Asset or fleet owner.
- Hazard assessor.
- Control owner.
- Action assignee.
- Competent inspector or engineer.
- Independent verifier.
- AI/model owner.
- Data and privacy owner.
- Security incident responder.
- Audit reviewer.

The same person should not approve their own high-consequence control implementation where separation of duties is required. Role assignments must be tenant- and domain-scoped. AXIS identity verification does not by itself establish professional competence or statutory authorisation.

## 21. Safety change management

Changes to assets, firmware, operating context, procedures, models, interfaces, data definitions or controls may affect safety assumptions.

Change workflow should:
1. Register proposed change.
2. Identify affected assets, hazards, controls and claims.
3. Assess impact using the approved domain process.
4. Identify new or changed hazards.
5. Review data and model applicability.
6. Obtain required approvals.
7. Implement under authorised change control.
8. Verify and record evidence.
9. Update affected safety records.
10. Monitor for unintended consequences.

AXIS must not treat a changed configuration as covered by an earlier assessment without documented impact review.

## 22. Cybersecurity and safety interaction

Cybersecurity failures can create or conceal safety-relevant conditions. The architecture should connect security events with safety review where justified, including:
- Device spoofing and telemetry manipulation.
- Compromised gateways or connectors.
- Malicious or unauthorised firmware.
- Replay and message injection.
- Model or data poisoning.
- Privileged account compromise.
- Denial of service and loss of monitoring.
- Tampering with safety evidence.

Security alerts must not automatically be classified as physical hazards without context. Conversely, loss of data integrity or monitoring availability may require safety authority review. Preserve separate security and safety workflows with controlled linkage.

## 23. Privacy, confidentiality and data governance

Safety information may include personal, employee, passenger, location, health or commercially sensitive details. Apply:
- Purpose limitation and minimisation.
- Role-scoped access and confidentiality controls.
- Location precision reduction where feasible.
- Retention and deletion rules.
- Lawful handling of incident and employee records.
- Processor and subprocessor review.
- Cross-border transfer assessment.
- Access logging and export controls.
- Restricted model-training permissions.

Do not expose personal details in broad fleet dashboards or event topics when aggregate or pseudonymous references suffice.

## 24. API and event architecture

Illustrative API resources:
- /v1/safety/hazards
- /v1/safety/signals
- /v1/safety/assessments
- /v1/safety/controls
- /v1/safety/actions
- /v1/safety/evidence-packages
- /v1/safety/escalations

Illustrative events:
- safety.signal.received
- safety.hazard.hypothesis_created
- safety.hazard.review_required
- safety.hazard.validated
- safety.assessment.recorded
- safety.escalation.sent
- safety.escalation.acknowledged
- safety.control.implementation_recorded
- safety.action.verification_required
- safety.evidence.gap_identified

These names are conceptual and must be reconciled with authoritative AXIS API, event and identity contracts before implementation. Apply tenant isolation, least privilege, idempotency, schema validation, rate limits and audit.

## 25. Reporting and safety performance indicators

Potential reporting measures:
- Open hazards by domain and status.
- Age of unresolved hazards.
- Escalation acknowledgement and routing performance.
- Mitigation action status and overdue reasons.
- Control verification completeness.
- Repeat hazard and incident patterns.
- Data quality and monitoring coverage.
- AI alert precision and false-negative evaluation.
- Evidence package completeness.
- Independent review findings.

Reports must state population, period, definitions, data completeness and exclusions. Do not use low incident counts as proof of safety; reporting volume can change with detection, reporting culture and exposure.

## 26. Resilience and degraded operation

Safety intelligence services may become unavailable or receive incomplete data. Requirements:
- Clearly indicate monitoring and service availability.
- Show last successful source update and data freshness.
- Preserve and queue events where authorised.
- Detect message gaps and replay duplicates safely.
- Notify responsible operators of material monitoring loss.
- Avoid presenting stale status as current.
- Maintain operator access to established safety procedures.
- Ensure failure of AXIS does not disable or impair underlying protective systems.

AXIS must not become a single point of failure for safety-critical operation. Existing safety systems must continue independently.

## 27. Implementation and assurance roadmap

### Phase 0 — Governance and use-case selection
Select one bounded advisory use case. Identify the domain authority, existing safety process, hazard taxonomy, data rights, escalation route and prohibited actions.

### Phase 1 — Hazard and evidence foundation
Implement hazard records, source registry, provenance, role controls, audit and manual evidence workflows. Integrate read-only sources only.

### Phase 2 — Human escalation and action tracking
Add configured escalation, acknowledgement, mitigation ownership, verification and closure workflows. Validate with tabletop exercises.

### Phase 3 — Detection and correlation
Introduce deterministic detection rules and event correlation with known limitations and controlled thresholds. Validate using authorised test and historical data.

### Phase 4 — AI-assisted safety intelligence
Evaluate narrowly scoped AI assistance, including false-negative analysis, human factors, explainability and independent review. Keep outputs advisory.

### Phase 5 — Domain expansion and assurance
Expand only after domain-specific review, operational validation, security/privacy assessment and formal sign-off. Maintain separate assurance evidence for each intended use.

No deployment date, detection accuracy, safety improvement, certification or regulatory approval is claimed.

## 28. Proposed acceptance criteria

These criteria define a future acceptance baseline; they are not proof of implementation or successful assurance.

1. Each hazard has a stable identifier and revision history.
2. Hazard records identify domain and operational context.
3. Observations, signals, anomalies and validated hazards are distinct states.
4. Every safety signal preserves source identity and timestamp.
5. Data quality and freshness are evaluated before hazard inference.
6. Unknown and stale data cannot be silently treated as normal.
7. Detection rules and models have named owners and versions.
8. Every AI hazard hypothesis links to supporting evidence.
9. Contradictory evidence and uncertainty are preserved.
10. Human authority validates hazard status.
11. Risk assessments identify method, version and scope.
12. Risk acceptance criteria are domain-authorised.
13. No universal risk matrix is imposed across all domains.
14. Initial and residual assessments are separately recorded.
15. Existing controls have owners and evidence references.
16. Control implementation is distinguished from effectiveness verification.
17. Safety actions have accountable owners and status history.
18. High-consequence actions support separation of duties.
19. Escalation routes are approved and tested.
20. Escalation delivery and acknowledgement are auditable.
21. AI cannot delay or replace established emergency procedures.
22. AXIS cannot issue unauthorised safety-critical actuation.
23. Manufacturer and statutory safety controls remain authoritative.
24. Safety assurance claims have explicit scope and exclusions.
25. Evidence packages preserve provenance and revision history.
26. AI-generated summaries retain material caveats and dissenting evidence.
27. Model evaluation includes false-negative and out-of-scope testing.
28. Model drift, rollback and suspension are governed.
29. Incident facts are distinguished from allegations and hypotheses.
30. Security events can be referred to safety review without conflating classifications.
31. Personal and location data are minimised and access-controlled.
32. Data sources and standards are cleared for intended use.
33. Public availability is not treated as commercial permission.
34. Monitoring loss and stale data are visibly indicated.
35. AXIS service failure does not impair underlying protective systems.
36. Domain-specific overlays have named technical and safety owners.
37. Change management assesses impacts on hazards and controls.
38. Reporting discloses population, period, definitions and completeness.
39. Tabletop and workflow tests validate escalation and degraded operation.
40. Production use requires domain, technical, security, privacy, rights and independent assurance sign-off.

## 29. Principal risks and mitigations

| Risk | Potential impact | Proposed mitigation |
|---|---|---|
| False negative | Hazard not surfaced | Conservative scope, false-negative testing and existing controls retained |
| False positive | Alert fatigue | Human triage, calibration and monitoring |
| Stale telemetry | False reassurance | Explicit freshness and monitoring-loss states |
| Incorrect context | Misclassified hazard | Asset identity and domain-context validation |
| Automation bias | Human over-reliance | Advisory labels, training and review controls |
| Unauthorised actuation | Physical harm | Read-only boundary and no control-plane authority |
| Poor risk model | Invalid risk acceptance | Domain-owned method and independent review |
| Evidence tampering | Weak assurance | Provenance, access control and immutable audit where feasible |
| Data rights failure | Legal/IP exposure | Rights registry and written-permission gate |
| Service outage | Loss of intelligence visibility | Degraded-mode indication and independent safety systems |
| Privacy breach | Exposure of sensitive data | Minimisation, role controls and retention governance |

## 30. Evidence discipline and assurance boundary

This specification is a proposed architecture. It does not establish that AXIS has detected a real hazard, prevented an incident, performed a safety assessment, verified a control, completed an independent safety case review or achieved regulatory compliance.

Any safety claim must be bounded to a defined asset, configuration, operating context, period and evidence set. It requires competent domain ownership, appropriate verification and validation, independent challenge where warranted, and acceptance by the authority responsible for the relevant process. A platform-generated report is not a certification or statutory approval.

## 31. Review gates and conclusion

Before operational use, require:
- Named domain safety authority and accountable operator.
- Documented use case, scope and prohibited actions.
- Authorised data and interface rights.
- Approved hazard taxonomy and risk method.
- Data quality and provenance evidence.
- Tested human escalation and acknowledgement.
- Control ownership and verification process.
- Security, privacy and AI risk review.
- Independent assurance appropriate to consequence.
- Degraded-mode and incident runbooks.
- Formal approval of each domain deployment.

The recommended starting point is a read-only safety evidence and escalation workflow that complements an existing safety management process. Begin with manually validated hazards and deterministic rules; introduce AI-assisted detection only after evaluation and governance are established. AXIS must remain independent of safety-critical control paths.

This document is not legal advice, a safety case, risk acceptance, safety certification, statutory approval, independent assurance report or proof of production readiness.

---
**End of document — AXIS-USHA-001 v1.0 — Proposed Engineering Architecture**
