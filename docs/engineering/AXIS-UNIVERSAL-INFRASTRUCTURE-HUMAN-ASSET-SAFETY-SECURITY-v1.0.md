# AXIS Universal Infrastructure, Human & Asset Safety-Security Architecture

**Document ID:** AXIS-SAFE-ARCH-001  
**Version:** 1.0  
**Date:** 24 December 2026  
**Status:** Proposed engineering baseline — subject to domain, legal, privacy and independent security review.

## 1. Purpose and positioning

The AXIS Safety & Security Intelligence vertical provides a cross-domain decision-support layer for protecting people, facilities, physical assets and critical infrastructure. It complements the seven mobility domains; it is not an eighth mobility domain.

The vertical is designed to connect authorised observations, inspection records, maintenance evidence, incident records, continuity plans and approved enterprise systems into traceable, tenant-isolated workflows.

The system is advisory. It does not replace emergency services, competent safety practitioners, structural/fire engineers, security operators, statutory authorities, certified protection systems or accountable human decision-makers.

## 2. Capability groups

1. **Human safety:** hazard intake and triage, voluntary lone-worker check-in assurance, crowd-safety observations and evacuation-readiness evidence.
2. **Facility and physical asset integrity:** structural inspection evidence, fire/life-safety readiness and environmental exposure records.
3. **Physical security:** access-control event review and security-incident evidence triage using authorised records.
4. **Critical infrastructure resilience:** utility dependency mapping, continuity dependency intelligence and outage-impact evidence.
5. **Workplace and contractor safety:** permit-to-work evidence completeness and control verification workflows.
6. **Cyber resilience:** six draft defensive Skills cover authorised asset inventory, vulnerability exposure prioritisation, secure-configuration posture, backup/recovery evidence, identity/access governance and security-event evidence correlation. They do not perform scanning, exploitation, credential handling, malware execution, persistence, lateral movement, exfiltration or automated remediation.

## 3. Initial Skill catalogue

The initial release contains 12 first-party baseline Skills:

| Skill | Primary purpose |
|---|---|
| Human Safety Hazard Intake & Triage | Evidence-backed hazard report prioritisation |
| Emergency Evacuation Readiness | Review evacuation plans, drills and readiness gaps |
| Crowd Safety Density Assessment | Review aggregated, non-identifying occupancy observations |
| Lone Worker Check-in Assurance | Review voluntary check-in events using pseudonymous references |
| Structural Asset Condition Risk | Prioritise documented inspection observations |
| Fire & Life Safety Readiness | Review inspection and readiness evidence |
| Critical Utility Resilience | Map utility dependencies and outage impacts |
| Physical Access Control Review | Review authorised access event exceptions |
| Security Incident Evidence Triage | Organise incident evidence and review workflow |
| Contractor Work Permit Safety | Review permit and approval evidence completeness |
| Environmental Exposure Risk Assessment | Prioritise recorded exposure observations |
| Business Continuity Dependency Intelligence | Map service dependencies and continuity gaps |

Cyber resilience Skills have been added as a defensive-only catalogue extension with a separate threat model and tests. Smart Infrastructure & Digital Twin adds six further draft Skills for asset identity, topology, telemetry quality, state reconciliation, maintenance lifecycle and utility dependencies. The reference implementation remains read-only and is not a live operational twin.

## 4. Common Skill contract

All Skills use the AXIS Universal Skill Manifest and JSON Schema contracts. Initial packages are:
- version 0.1.0;
- lifecycle `draft`;
- `commercialUseAllowed=false`;
- network disabled;
- no third-party runtime dependencies;
- tenant isolation required;
- human approval required;
- security review marked `not_reviewed`;
- not approved for production.

Inputs use pseudonymous subject references, authorised source references, timezone-aware observation timestamps, evidence references and bounded observation records. Supplied severity is treated as an input from an authorised process, not an AI-generated safety rating.

Outputs are `INFORMATIONAL`, include a deterministic record digest, require human review and explicitly state that no automated action was issued.

## 5. Safety and security invariants

- **Human authority:** a qualified, accountable person owns emergency, safety, access, maintenance and operational decisions.
- **No actuation:** Skills cannot issue actuator commands, remote unlock/shutdown, alarm disablement, fire suppression commands, interlock overrides, evacuation orders or machinery control.
- **No autonomous dispatch:** AXIS may prepare a structured handoff, but must not independently dispatch responders or contact emergency services without a separately approved, legally reviewed human-authorised workflow.
- **Privacy by design:** no facial recognition, biometric templates, covert surveillance, direct personal identifiers or continuous worker location tracking in these baseline Skills.
- **Purpose limitation:** only data necessary for the declared safety/security purpose is accepted.
- **Tenant isolation:** every read, decision, quota reservation and evidence event must be bound to authenticated tenant and actor context.
- **Evidence provenance:** preserve source reference, timestamp, digest, chain-of-custody metadata and reviewer identity; a hash alone does not prove source authenticity.
- **Fail safe:** missing, stale, contradictory or unauthorised evidence produces an explicit blocked/review-required result, never a false assurance.
- **Accessibility and inclusion:** evacuation and crowd workflows must account for accessible routes, mobility needs, language and vulnerable populations without profiling individuals.
- **No generic universal thresholds:** structural, fire, environmental and occupancy criteria must be jurisdiction-, facility-, use- and engineering-specific and supplied by competent authorities.
- **Separation of duties:** submitter, reviewer, approver and administrator roles must be separated for high-consequence workflows.
- **Auditability:** decisions, policy versions, approvals, exceptions and evidence access must be append-only and reviewable.

## 6. Reference architecture

1. **Authorised source adapters:** BMS, CMMS/EAM, access-control logs, inspection systems, work-permit platforms, environmental sensors and continuity records. Each connector requires documented authority, purpose, scope and data rights.
2. **Identity and tenant context:** OIDC/OAuth2, MFA, RBAC/ABAC, organisation/site boundaries and short-lived service identities.
3. **Evidence intake:** schema validation, source provenance, timestamp validation, malware scanning for files, content limits, duplicate detection and quarantine.
4. **Asset and site graph:** facilities, zones, utilities, assets, dependencies, inspection records and service relationships.
5. **Safety/security Skills:** deterministic evidence normalisation, rule evaluation against approved criteria and human-readable explanations.
6. **GCTI policy plane:** purpose, permission, jurisdiction, data-class, approval, risk and retention policy checks.
7. **Orchestration:** human approval gates, incident workflow, escalation routing and idempotent task handoff.
8. **Evidence vault:** immutable event history, signed approvals, source digests, chain-of-custody and retention enforcement.
9. **API and integration layer:** tenant-scoped APIs, signed webhooks, replay protection, rate limits and connector health monitoring.
10. **Observability and response:** tamper-evident audit, operational monitoring, incident response, recovery and service-level reporting.

## 7. Priority and escalation semantics

The current baseline only maps a supplied observation severity (1–5) to a transparent review-priority band. It is not a predictive model, engineering risk score, medical assessment, threat determination or substitute for an approved site risk matrix.

Before live use, each customer must configure:
- approved hazard taxonomy and severity matrix;
- site- and jurisdiction-specific thresholds;
- competent reviewer roles and on-call responsibility;
- emergency contact and escalation procedures;
- response time objectives and fallback procedures;
- accessible evacuation and communication requirements;
- evidence retention and legal hold rules.

A critical or urgent flag must not imply that an emergency service has been contacted or that a protective action has been performed.

## 8. Security engineering baseline

- threat modelling across tenant boundary, source ingestion, insider misuse, compromised connectors, malicious files and model/prompt injection;
- deny-by-default network and filesystem access;
- signed builds, package attestations, SBOM and dependency policy;
- secrets from managed vault/KMS; never expose credentials to model context or Skill inputs;
- independent sandbox with no egress by default, CPU/memory/time quotas and process isolation;
- encryption in transit and at rest, key rotation and revocation;
- append-only evidence and separate privileged roles;
- backup immutability, tested restore, RPO/RTO objectives and disaster recovery exercises;
- vulnerability management, secure configuration baselines and coordinated incident response;
- independent penetration testing and safety/security assurance before production.

## 9. Data governance and privacy

- establish a documented lawful basis, purpose, controller/processor roles and data-sharing agreements before ingestion;
- use pseudonymous identifiers and aggregate data wherever possible;
- avoid collecting health, biometric or precise location data unless separately justified, legally reviewed and explicitly approved;
- define retention by data class and jurisdiction; apply deletion, legal hold and subject-rights workflows;
- restrict sensitive incident records to authorised roles and record every access;
- perform privacy impact assessments and accessibility impact assessments where required;
- exclude public datasets, code and standards content unless licences permit the intended use.

## 10. Verification plan

Required test layers:
1. Unit tests for each Skill's input contract, deterministic output, tenant binding, forbidden fields and failure states.
2. Manifest and schema conformance for every package.
3. Property-based and fuzz testing for malformed records, Unicode, size limits, timestamps and unexpected fields.
4. Integration tests for Registry → GCTI → Runtime → API → Evidence.
5. Multi-tenant isolation and privilege-escalation negative tests.
6. Concurrency, idempotency, replay and quota settlement tests.
7. Connector contract tests using synthetic fixtures; production data only with documented rights.
8. Tabletop exercises for evacuation, fire/life safety, physical security, utility outage and business continuity.
9. Independent security review, privacy/legal review and competent domain professional review.
10. Site acceptance tests and signed operational approval before any production workflow.

## 11. Deployment gates

No Skill may move from draft to approved-for-testing or production solely because CI passes. Required gates include:
- verified source authority and evidence quality;
- approved site/jurisdiction policy;
- qualified human reviewer and escalation ownership;
- legal, privacy and accessibility approval;
- safety case / hazard analysis where applicable;
- independent cybersecurity review;
- tested backup, recovery and incident response;
- explicit customer operational acceptance;
- licensing and commercial rights clearance.

## 12. Current implementation boundary

The repository currently contains 12 draft Safety & Security Skills with read-only reference logic, schemas and unit-test suites. They are catalogued alongside the mobility Skills. CI validates package contracts and synthetic behaviour only.

Not implemented or not evidenced by this baseline: live facility integrations, live sensor ingestion, real emergency dispatch, physical access control, fire panel/BMS control, structural engineering analysis, certified fire engineering, site-specific risk models, production identity/KMS deployment, independent security assurance, operational certification or commercial-use permission.

This document is an engineering baseline, not a safety certification, regulatory opinion, emergency plan, professional engineering report or guarantee of protection.


## 9. Smart Infrastructure & Digital Twin extension

The cross-domain vertical now includes six draft Skills for asset identity, spatial/topology mapping, telemetry metadata quality, snapshot reconciliation, maintenance lifecycle evidence and utility dependency impact. The separate `services/infrastructure-digital-twin` core validates bounded tenant-scoped snapshots, asset uniqueness, evidence-linked relationships, timezone-aware timestamps and deterministic hashes; it compares supplied snapshots without asserting live asset state.

No live BMS, SCADA, IoT, GIS, CMMS or access-control connectors are implemented. No operational write path, actuator command, alarm, utility switching, machinery control, emergency dispatch or automated maintenance order is permitted. Site topology and utility dependencies are sensitive operational data and require least privilege, purpose limitation, source authority, retention controls and audit. The implementation is a synthetic/reference baseline only; it is not a production digital twin or safety assurance.
