# AXIS Global Mobility Safety Case & Hazard Management Framework

**Document ID:** AXIS-SAFETY-CASE-001  
**Version:** 1.0  
**Status:** Proposed Engineering & Safety Governance Specification — Subject to Domain Expert Review, Validation and Approval  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/safety/AXIS-SAFETY-CASE-001-v1.0.md`

---

## 1. Purpose

This document defines a proposed framework for identifying hazards, managing safety-related risks, assembling structured safety evidence and controlling the introduction or change of AXIS capabilities across seven mobility domains:

1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

It establishes a repeatable safety-case lifecycle and governance model. It does not claim that AXIS has completed a safety case, hazard analysis, certification, regulatory assessment or operational approval. A project-specific safety case must be developed by competent people for a defined system, use case, operator, asset class, operating environment and jurisdiction.

## 2. Safety boundary and intended role

AXIS is an intelligence, evidence, integration and workflow layer. It may support the identification, analysis, communication and documentation of risk. It is not, by default, a safety-critical control system.

AXIS must not replace, bypass, inhibit or issue commands to:
- Manufacturer protection electronics or battery management and protection systems.
- Aircraft flight-critical or airworthiness systems.
- Railway signalling, interlocking, train protection or movement-authority systems.
- Maritime navigation, propulsion protection or emergency systems.
- Vehicle braking, steering, traction or other safety-critical controls.
- Statutory inspections, accredited testing, approved maintenance programmes or qualified professional judgement.

Any proposed connection to a safety-related system requires a separate interface hazard analysis, safety requirements, assurance strategy and approval by the responsible system owner and competent authorities where applicable. An advisory output must never be represented as an operational command or safety clearance.

## 3. Safety principles

- **Defined context:** Every safety assessment has a bounded system, intended use, operating context and explicit exclusions.
- **Hazard-led:** Identify hazardous conditions and credible causal paths before selecting controls.
- **Evidence-based:** Claims are supported by traceable, current and rights-cleared evidence.
- **Domain-specific:** Hazard definitions, severity, likelihood, acceptance criteria and controls are set for the relevant domain and jurisdiction.
- **Independent challenge:** High-consequence claims and safety arguments receive review independent of their authors where appropriate.
- **Human accountability:** Decisions reserved to competent people remain with those people and the accountable operator.
- **No silent safe state:** Missing, stale, conflicting or unavailable information must not be interpreted as proof of safety.
- **Lifecycle control:** Safety is reassessed after changes, incidents, new evidence and operational feedback.
- **Transparent limitations:** Uncertainty, assumptions, exclusions and residual risks are explicit.
- **Rights-cleared materials:** Datasets, software, standards material and other content may be used only where documented permission or licence terms allow the intended use, including commercial use where relevant. Public availability alone is not permission.

## 4. Safety case structure

A safety case is a structured argument, supported by evidence, that a defined system is acceptably safe for a specified intended use within stated assumptions and operating conditions. It is not a generic certificate and cannot be transferred automatically between domains, operators, asset types or jurisdictions.

Each AXIS project safety case should contain:

| Element | Required content |
|---|---|
| Scope and context | System boundary, intended use, users, assets, environment, jurisdiction and exclusions. |
| Top-level safety claim | Precisely worded claim about the defined system and operating context. |
| Subclaims | Claims covering hazards, requirements, controls, verification, operations and lifecycle. |
| Argument | Reasoning showing how evidence supports each claim and addresses assumptions. |
| Evidence | Analyses, test results, inspections, reviews, configuration records and operational evidence. |
| Assumptions | Explicit assumptions, owner, validation method and expiry/review trigger. |
| Limitations | Known gaps, uncertainty, unsupported conditions and excluded use cases. |
| Residual risk | Remaining risks, rationale, owner, monitoring and acceptance authority. |
| Approval | Named accountable roles, review records, decision date and conditions. |

The safety case must be versioned and linked to the exact software, model, policy, configuration, interface and operational procedure versions assessed.

## 5. Governance and accountabilities

The project must appoint named individuals or organisations to the following roles. One person may hold multiple roles only where conflicts are identified and controlled.

- **Accountable system owner:** Defines the intended use, resources, risk appetite within applicable obligations and operational ownership.
- **Safety manager:** Coordinates the safety plan, hazard register, review gates and evidence completeness.
- **Domain engineering authority:** Confirms technical assumptions and domain-specific requirements.
- **Hazard owners:** Own the analysis and treatment of assigned hazards.
- **Software and AI owners:** Maintain implementation traceability, model documentation, change control and technical evidence.
- **Data and integration owners:** Confirm provenance, permissions, quality, interface assumptions and source failure handling.
- **Operations owner:** Defines procedures, training, monitoring, escalation and incident response.
- **Independent reviewer:** Challenges the safety argument and evidence with sufficient independence and competence.
- **Approval authority:** Makes the release or operational-use decision within its delegated authority.

The developer of a feature must not self-declare that all safety obligations are satisfied. The accountable operator and relevant competent authorities retain their own decision responsibilities.

## 6. Hazard management lifecycle

1. **Define context:** Record system boundary, use, environment, users, interfaces, operating modes and exclusions.
2. **Identify hazards:** Use structured workshops, operational knowledge, incident learning, interface analysis and domain expertise.
3. **Identify causes and consequences:** Consider component failures, software faults, human factors, environmental conditions, misuse and external dependencies.
4. **Estimate risk:** Apply the approved domain-specific method and record uncertainty and evidence limitations.
5. **Select controls:** Prefer elimination and prevention, then engineered safeguards, detection/mitigation and procedural controls as appropriate.
6. **Allocate requirements:** Convert selected controls into testable, owned and traceable requirements.
7. **Verify controls:** Demonstrate that each control is correctly implemented and effective within its stated scope.
8. **Assess residual risk:** Re-evaluate risk after controls and document unresolved concerns.
9. **Review and approve:** Obtain the required technical, operational and independent reviews.
10. **Monitor in operation:** Track indicators, incidents, near misses, control performance and changes.
11. **Reassess:** Reopen analysis when assumptions, configuration, data, models, policy, environment or intended use changes.

Hazard status must not be closed merely because a mitigation has been proposed. Closure requires evidence that the assigned control has been implemented, verified and accepted by the authorised owner.

## 7. Hazard identification methods

The project should select methods appropriate to system complexity and domain. Possible methods include:

- Preliminary Hazard Analysis (PHA).
- System Hazard Analysis (SHA).
- Subsystem and interface hazard analysis.
- Failure Modes and Effects Analysis (FMEA).
- Failure Mode, Effects and Criticality Analysis (FMECA), where justified.
- Fault Tree Analysis (FTA).
- Event Tree Analysis (ETA).
- Bow-tie analysis.
- Software hazard analysis.
- Human factors and task analysis.
- Cybersecurity threat analysis where cyber events can create or conceal safety hazards.
- Operational scenario and misuse analysis.
- Common-cause and dependent-failure analysis.

No single method is sufficient for every system. The selected method, assumptions, competence requirements and limitations must be documented. Do not insert unsupported probability estimates or universal risk thresholds.

## 8. Hazard register

Maintain a controlled hazard register. Each record should include at least:

- Unique hazard identifier and title.
- System, subsystem, domain and asset class.
- Hazardous condition and operating mode.
- Initiating causes and contributing factors.
- Foreseeable consequences and affected parties.
- Existing preventive and mitigative controls.
- Initial risk assessment and method/version.
- Required additional controls and linked safety requirements.
- Control owner and due date.
- Verification evidence and acceptance criteria.
- Residual risk and rationale.
- Assumptions, dependencies and evidence references.
- Status, review history and approval authority.
- Date identified, last reviewed and next review trigger.

Recommended lifecycle states: `OPEN`, `ANALYSIS_IN_PROGRESS`, `CONTROL_DEFINED`, `IMPLEMENTATION_IN_PROGRESS`, `VERIFICATION_PENDING`, `RESIDUAL_RISK_REVIEW`, `ACCEPTED_WITH_CONDITIONS`, `CLOSED`, `REOPENED`, `REJECTED`.

A closed hazard remains in the historical record. It must be reopened if a control fails, an assumption is invalidated or new evidence changes the assessment.

## 9. Risk assessment and acceptance

Risk assessment must use the method approved for the applicable domain, asset, operator and jurisdiction. The project must define severity categories, likelihood categories, exposure assumptions, risk matrix or quantitative method, uncertainty treatment and decision authority before scoring hazards.

AXIS must not apply one universal risk matrix across aviation, maritime, railway, road, heavy equipment, public transport and micromobility. Numerical thresholds must not be invented for convenience or inferred from another domain without a documented justification and approval.

Risk acceptance must:
- Be made by the designated authority with the required competence and delegation.
- Consider legal, regulatory, contractual and operator requirements.
- Account for affected people, foreseeable misuse and operational context.
- Record evidence, uncertainty, assumptions and alternative controls considered.
- Identify conditions, monitoring, expiry and reassessment triggers.
- Never waive a mandatory legal or regulatory requirement.

Where risk cannot be demonstrated to be acceptable, the use case must remain restricted, redesigned, suspended or rejected.

## 10. Safety requirements and traceability

Each hazard control must be translated into one or more requirements that are clear, testable, uniquely identified and assigned to an owner. Maintain bidirectional traceability:

`Hazard → Safety Claim → Safety Requirement → Design Control → Implementation → Verification Evidence → Approval`

Requirements should identify:
- Required behaviour and the conditions under which it applies.
- Relevant domain, asset class and system boundary.
- Safe handling of missing, invalid, stale or contradictory inputs.
- Timing, availability and failure behaviour where relevant.
- Responsible component and accountable owner.
- Verification method and objective acceptance criteria.
- Dependencies, assumptions and linked hazards.

A requirement is not verified solely because documentation says it is implemented. Evidence must be generated by an appropriate review, analysis, inspection or test.

## 11. AXIS-specific hazard themes

The following are candidate hazard areas for analysis, not claims that AXIS currently exhibits or detects them:

- Incorrect asset identity or configuration resolution.
- Inaccurate, stale, incomplete or misaligned telemetry.
- False reassurance from an AI estimate or confidence display.
- False alarm, missed warning or inappropriate prioritisation.
- Domain policy or threshold applied to the wrong asset or jurisdiction.
- Model drift, data leakage, bias or out-of-scope inference.
- Prompt injection or malicious content influencing an agent workflow.
- Unauthorised tool invocation or excessive agent permissions.
- Connector compromise, forged data, replay or message tampering.
- Cross-tenant disclosure or incorrect data association.
- Notification failure, delayed escalation or unacknowledged warning.
- Human over-reliance, automation bias or unclear responsibility.
- Uncontrolled configuration, model or policy update.
- Conflicting instructions from AXIS and an authoritative operator procedure.
- Loss of cloud, edge, communications or external data dependencies.
- Incorrect deletion, retention or provenance handling affecting evidence.

Each candidate must be assessed for the actual use case. Controls may include data-quality gates, explicit unavailable states, bounded permissions, human review, version pinning, audit trails, independent verification, fail-closed workflow restrictions and operational procedures.

## 12. Domain-specific safety considerations

### 12.1 Road and electric mobility

Assess vehicle and battery configuration, chemistry, manufacturer constraints, BMS interfaces, charging context, maintenance evidence and workshop/fleet procedures. AXIS must not override protection electronics, establish universal battery safety thresholds or declare a vehicle safe to operate.

### 12.2 Aviation

Assess aircraft and component type, approved maintenance data, airworthiness context, operator procedures, software/interface assurance and the consequences of misleading maintenance or condition information. AXIS outputs cannot replace licensed personnel, approved maintenance organisations or certified aviation systems.

### 12.3 Maritime

Assess vessel and machinery class, operating area, environmental conditions, maintenance and survey context, communications resilience and emergency-system boundaries. AXIS must not replace navigation safeguards, statutory surveys or vessel safety management responsibilities.

### 12.4 Railway

Assess rolling stock, infrastructure interfaces, signalling and interlocking boundaries, degraded modes, maintenance rules and railway safety management arrangements. AXIS must not issue movement authorities or control signalling or train protection functions.

### 12.5 Heavy equipment

Assess machine class, attachments, load, duty cycle, terrain, operator exposure, hydraulic and power systems, maintenance and inspection requirements. AXIS must not substitute for competent inspection or manufacturer safeguards.

### 12.6 Public transport

Assess vehicle-level hazards as well as fleet-level aggregation, route and passenger exposure, maintenance scheduling and operator escalation. Fleet averages must not conceal an individual asset with an unresolved hazard.

### 12.7 Micromobility

Assess device and battery configuration, charging, structural integrity, braking, usage intensity, maintenance and local operating rules. AXIS estimates must not be represented as product certification or a formal safety inspection.

## 13. Verification, validation and assurance evidence

The safety plan must distinguish:
- **Verification:** Evidence that a requirement or control has been implemented correctly.
- **Validation:** Evidence that the system meets the needs of its intended users and use context.
- **Safety assurance:** The structured argument that the identified hazards are controlled sufficiently for the defined intended use.
- **Independent assessment:** A review by a suitably competent party with an appropriate degree of independence.

Evidence may include requirements reviews, design analyses, code review, static analysis, unit/integration/system tests, fault injection, security tests, human-factors evaluation, domain-specific trials, operational simulations and independent assessments.

Test environments and datasets must be representative enough for the claim being made. Synthetic tests alone do not establish real-world safety performance. Any dataset, test corpus, standard excerpt, library or third-party material must have documented rights for the intended use. Where permission is unclear, exclude it until written permission is obtained.

## 14. Change impact and configuration management

A safety impact assessment is required before material changes to:
- System boundary, intended use or operating environment.
- Asset classes, domain profiles or jurisdictions.
- Models, prompts, agent tools, decision logic or thresholds.
- Data sources, schemas, mappings or quality rules.
- APIs, connectors, protocols or edge/cloud topology.
- Identity, access control, tenancy or security architecture.
- Human workflows, escalation paths or operational procedures.
- Third-party dependencies or hosting arrangements.

Changes must be linked to affected hazards, claims, requirements, tests and approvals. Emergency changes require documented authorisation, compensating controls, monitoring and retrospective review. Rollback must be planned and tested where applicable.

## 15. Operational readiness and release gates

No capability should progress to operational use solely because development is complete. The release authority should require a documented gate review covering:

1. Defined and approved scope and intended use.
2. Completed hazard identification and risk assessment for that scope.
3. Assigned owners for all open hazards and controls.
4. Verified safety requirements and traceability.
5. Evidence supporting the safety case claims.
6. Domain expert and independent reviews as required.
7. Data rights, privacy, security and integration approvals.
8. Human roles, training, procedures and escalation routes.
9. Monitoring, incident response, recovery and rollback arrangements.
10. Explicit acceptance of residual risks by the authorised operator.
11. Required external or regulatory approvals, where applicable.
12. Defined restrictions, expiry dates and reassessment triggers.

A failed or incomplete gate means the feature remains in development, test, shadow or otherwise restricted mode as specified by the accountable authority. No status label in a repository substitutes for a signed operational approval.

## 16. Incident, near-miss and learning process

The operator should define processes to report, triage, preserve evidence, investigate and learn from incidents and near misses involving AXIS or its outputs. The process should:
- Protect people and follow the operator's established emergency and incident procedures first.
- Preserve relevant logs, data lineage, model/policy versions and configuration.
- Distinguish technical failure, data failure, human factors and organisational contributors.
- Assess whether warnings were generated, delivered, acknowledged and acted upon.
- Identify affected assets, tenants, users and decisions where feasible.
- Notify accountable parties and authorities where required.
- Record corrective and preventive actions with owners and due dates.
- Reassess hazards and reopen affected safety-case claims.
- Share lessons only under lawful, privacy-preserving and contractually permitted arrangements.

AXIS incident analytics must not replace statutory reporting or an operator's formal investigation duties.

## 17. Documentation and evidence management

Maintain controlled records for:
- Safety plan and system definition.
- Hazard analyses and hazard register.
- Safety requirements and traceability matrix.
- Safety case claims, arguments and evidence.
- Design and interface assessments.
- Verification and validation reports.
- Model and data governance records.
- Independent reviews and action closure.
- Training, operational procedures and competency records.
- Release decisions, restrictions and residual-risk acceptance.
- Incidents, near misses and corrective actions.
- Change-impact assessments and configuration baselines.

Records must have access control, integrity protection, version history, retention rules and documented deletion/legal-hold handling. Evidence must remain attributable to its source and context.

## 18. Proposed implementation roadmap

| Phase | Work | Required exit evidence |
|---|---|---|
| 0 — Scope | Select one bounded use case, domain, asset class, operator and jurisdiction. | Approved system definition, accountable owners and safety plan. |
| 1 — Hazard baseline | Conduct preliminary hazard analysis and interface review. | Reviewed hazard register, assumptions and initial risk assessment. |
| 2 — Requirements | Define safety claims, controls and testable requirements. | Traceability matrix and approved control ownership. |
| 3 — Prototype assurance | Build a restricted advisory prototype and verify safety-related workflow controls. | Test reports, limitations, data-rights review and updated hazard analysis. |
| 4 — Independent review | Challenge the argument, evidence, assumptions and residual risks. | Review report and disposition of findings. |
| 5 — Controlled pilot | Operate only within an approved, monitored and restricted pilot scope. | Pilot evidence, incident/near-miss review and operator decision. |
| 6 — Operational release | Release only after all applicable readiness gates and approvals. | Signed release decision, conditions, monitoring and rollback plan. |
| 7 — Lifecycle assurance | Monitor performance and reassess changes and incidents. | Periodic safety review and maintained safety case. |

No fixed delivery date is implied. Each phase is evidence-gated and may require iteration or termination.

## 19. Acceptance criteria for this framework

This specification is ready for detailed project tailoring only when:
- A real project has defined its system boundary and intended use.
- Accountable safety and engineering roles are assigned.
- The applicable domain risk method is selected and approved.
- Hazard-register fields and lifecycle states are implemented in the chosen governance process.
- Safety requirements have owners and verification methods.
- Evidence and configuration traceability are established.
- Rights, privacy, security and operational dependencies are addressed.
- Review independence and release authority are defined.

These are framework acceptance criteria, not evidence that an implementation has passed them.

## 20. Open decisions

Before a project-specific safety case is baselined, determine:
- Which domain and use case is first in scope.
- Which operator and asset class are involved.
- Applicable jurisdiction, legislation, standards and contractual requirements.
- System boundary and any safety-related interfaces.
- Risk assessment method and acceptance authority.
- Competence and independence requirements for reviewers.
- Evidence sources, permissions and retention periods.
- Verification strategy, test environments and validation data.
- Operational restrictions, monitoring and stop criteria.
- Required external approvals or assurance activities.

## 21. Status and limitations

AXIS-SAFETY-CASE-001 v1.0 is a proposed framework specification. It is not a completed safety case, hazard analysis, FMEA, certification, regulatory approval, accredited test report, independent assurance opinion or evidence of implementation. It does not establish that any AXIS capability is safe for operational use. Project-specific safety claims require competent domain analysis, appropriate evidence, independent challenge where required and formal acceptance by the responsible authority. All operational use remains subject to applicable laws, standards, operator procedures and qualified human oversight.
