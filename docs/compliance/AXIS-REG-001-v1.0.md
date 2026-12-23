# AXIS Global Mobility Regulatory Intelligence & Compliance Architecture

**Document ID:** AXIS-REG-001  
**Version:** 1.0  
**Status:** Proposed Engineering Specification — Subject to Legal, Regulatory, Domain Expert and Technical Review  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/compliance/AXIS-REG-001-v1.0.md`

---

## 1. Purpose

This document defines a proposed regulatory intelligence and compliance-support architecture for AXIS Universal Global Mobility Intelligence Infrastructure across seven mobility domains:

1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

The capability is intended to help authorised organisations organise regulatory obligations, map requirements to internal controls, monitor changes, identify potential gaps and maintain traceable evidence for human review.

AXIS is not a law firm, regulator, notified body, certification body, accredited testing laboratory or substitute for qualified legal and compliance professionals. An AI-generated interpretation is not a legal opinion or regulatory approval. Applicability and compliance conclusions must be reviewed by appropriately qualified people for the relevant jurisdiction, entity, product, activity and date.

This specification describes a proposed architecture. It does not establish that the services, regulatory datasets, integrations or compliance determinations have been implemented, validated or approved.

## 2. Design principles and boundaries

- **Jurisdiction-aware:** Requirements are mapped to jurisdiction, effective dates, entity type, asset class, activity and relevant operating context.
- **Source traceability:** Every regulatory record links to an identifiable authoritative source, publication version and retrieval date.
- **No invented obligations:** AXIS must not manufacture legal requirements, applicability or deadlines where evidence is missing.
- **Human legal review:** Ambiguous, conflicting, high-impact or consequential interpretations require qualified review.
- **Temporal accuracy:** Preserve publication, adoption, entry-into-force, transition, amendment and repeal dates separately.
- **Evidence-led:** Compliance status must reference evidence, control scope, owner, review date and limitations.
- **Separation of concepts:** A requirement, internal control, evidence item, assessment result and formal approval are distinct objects.
- **No implied certification:** A dashboard status or completed checklist is not a certificate, statutory approval or guarantee of compliance.
- **Rights-cleared information:** Regulatory texts, standards, datasets, software and third-party content may be used only under documented licences or permissions allowing the intended use, including commercial use where relevant. Public availability does not itself grant permission. Exclude unclear-rights materials pending written permission and preserve attribution or share-alike conditions.
- **Security and privacy:** Apply least privilege, tenant isolation, purpose limitation, retention controls and auditability.

## 3. Regulatory intelligence capability map

| Capability | Responsibility |
|---|---|
| Regulatory Source Registry | Catalogue authoritative regulators, official gazettes, legislation portals and standards bodies. |
| Source Ingestion | Import permitted documents, notices, metadata and change notifications. |
| Document & Version Manager | Preserve source identity, version, dates, amendments and supersession links. |
| Regulatory Classification | Classify by jurisdiction, domain, asset, activity, topic and issuing authority. |
| Requirement Extraction | Propose structured requirement candidates with exact source references and confidence limitations. |
| Applicability Assessment | Support a reviewer in deciding whether a requirement applies to a specific entity or use case. |
| Obligation & Control Registry | Map approved obligations to internal controls, owners and evidence. |
| Change Monitoring | Detect new publications, amendments, consultations, corrections and repeals. |
| Gap Assessment | Compare approved requirements and controls with documented evidence. |
| Compliance Workflow | Route review, approval, remediation, exceptions and escalation. |
| Evidence & Audit Store | Preserve provenance, decisions, evidence references and history. |
| Reporting & Export | Produce scoped reports with status definitions, caveats and source citations. |

The architecture may be implemented as modular services. The technology stack, hosting model, service-level objectives and integrations require separate implementation decisions.

## 4. Regulatory source governance

Each source record should include:
- Source identifier and official issuing authority.
- Jurisdiction and territorial scope.
- Official title, document type and stable source reference.
- Publication and retrieval timestamps.
- Version, amendment and correction identifiers where available.
- Effective, commencement, transition and expiry dates where stated.
- Source language and translation provenance.
- Copyright, licence, access and reuse conditions.
- Integrity hash and archival reference where legally permitted.
- Source owner, monitoring method and last verification date.
- Reliability classification and known limitations.

Preferred sources are official legislation portals, official gazettes, regulators and recognised standards bodies. Secondary commentary may help discovery but must not be treated as authoritative text. A search result snippet is not sufficient evidence for a legal obligation.

If an official source is unavailable, altered, paywalled or unclear about reuse rights, record the limitation and do not silently substitute an unofficial copy as authoritative. Standards may be copyrighted or licensed; store metadata and lawful references rather than copying protected text without permission.

## 5. Regulatory data model

The proposed logical model contains the following entities:

- **Jurisdiction:** Country, territory, subnational region or supranational legal area.
- **Authority:** Regulator, ministry, legislature, standards body or other issuing organisation.
- **Source:** Official publication, legal instrument, notice or permitted reference.
- **SourceVersion:** A dated version, amendment, corrigendum or consolidated edition.
- **RegulatoryTopic:** Safety, vehicle approval, battery, environment, emissions, cybersecurity, data protection, transport operations and other topics.
- **RequirementCandidate:** Extracted or manually entered candidate statement awaiting review.
- **ApprovedRequirement:** A reviewed, scoped and versioned obligation or requirement.
- **ApplicabilityProfile:** Entity, product, activity, asset class, geography and conditions used to assess relevance.
- **InternalControl:** Organisation-defined measure intended to address one or more approved requirements.
- **ControlMapping:** Reviewed relationship between a requirement and a control.
- **EvidenceRecord:** Documented proof, record or observation with provenance and permissions.
- **Assessment:** Time-bounded review of a defined scope against approved requirements and evidence.
- **Gap:** A finding requiring clarification, remediation or acceptance by an authorised person.
- **Action:** Corrective task, owner, due date, priority and closure evidence.
- **ReviewDecision:** Attributable human determination, rationale, scope and date.
- **ChangeEvent:** Publication, amendment, correction, repeal, interpretation update or source-status change.

Identifiers must be stable and non-semantic where practical. Version history must be retained; updates must not silently overwrite the basis of an earlier assessment.

## 6. Requirement extraction and interpretation

AI may assist with document classification, candidate obligation extraction, topic tagging, summarisation and cross-reference discovery. It must not independently convert unreviewed text into an approved legal obligation.

Each requirement candidate should retain:
- Exact title and source locator (article, section, clause or page where available).
- Source version and publication metadata.
- Original language text reference and translation status.
- Extracted candidate statement clearly marked as a paraphrase.
- Identified subject, action, object, condition and exception, where discernible.
- Potential applicability dimensions.
- Model/tool version and extraction timestamp.
- Confidence or uncertainty description, not an unsupported probability.
- Reviewer, review status and decision rationale.

A qualified reviewer must compare the candidate against the lawful source text, context, definitions, exceptions, amendments and relevant guidance before approval. Where wording is ambiguous or legal interpretation is material, route to qualified legal or regulatory counsel.

## 7. Applicability and jurisdiction profiles

Applicability is not determined by geography alone. It may depend on:
- Legal entity and establishment.
- Manufacturer, importer, distributor, operator, owner or service-provider role.
- Product, asset class, component and intended use.
- Activity performed and market in which it is placed or operated.
- Technical characteristics, capacity, energy source or operating category.
- Public/private use and relevant exemptions.
- Territorial reach and cross-border activities.
- Effective date, transition provisions and grandfathering.
- Contractual obligations and voluntary commitments, separately labelled from law.

An applicability assessment should return one of:
- `APPLIES` — reviewed and supported for the defined scope.
- `DOES_NOT_APPLY` — reviewed with documented rationale.
- `POTENTIALLY_APPLIES` — requires further facts or expert review.
- `NOT_ASSESSED` — no assessment has been completed.
- `CONFLICTING_INTERPRETATION` — sources or interpretations require resolution.
- `OUT_OF_SCOPE` — excluded from the current assessment boundary.

These are workflow states, not legal conclusions by themselves. Every result must specify its scope, date, source basis, reviewer and limitations.

## 8. Compliance control mapping

An approved requirement may map to one or more organisation-defined controls. A control record should include:
- Control identifier, description and objective.
- Linked approved requirements and applicability profiles.
- Control owner and accountable approver.
- Preventive, detective or corrective classification.
- Operating frequency and scope.
- Implementation description and dependencies.
- Evidence expected and evidence location.
- Test or review procedure.
- Effectiveness result and last/next review date.
- Exceptions, compensating controls and residual gaps.

A mapping indicates an intended relationship; it does not prove that the control is effective. One control may only partially address a requirement. Partial coverage must be explicit and justified.

## 9. Evidence management

Evidence records should capture:
- Unique evidence ID and document/reference location.
- Issuer, source system or responsible person.
- Creation, collection and relevant validity dates.
- Asset, product, entity, site and jurisdiction scope.
- Integrity and authenticity checks performed.
- Applicable requirement and control references.
- Evidence type: test, inspection, training, policy, transaction, maintenance record or other.
- Licence, contractual permission and permitted purpose.
- Confidentiality, personal-data classification and access restrictions.
- Reviewer, review date, outcome and limitations.
- Expiry, supersession, correction and retention rules.

AXIS must distinguish self-declared evidence, supplier statements, internal records, independent test reports and formal approvals. Evidence must not be labelled verified merely because it was uploaded. Verification method and reviewer must be recorded.

## 10. Regulatory change monitoring

The change-monitoring service should support:
- Scheduled checks of permitted authoritative sources.
- Official feeds, APIs, subscriptions or notices where available and authorised.
- Detection of new documents, amendments, corrections, consultations and repeals.
- Version comparison and affected-topic identification.
- Candidate impact mapping to approved requirements, controls and assessments.
- Human triage and approval before changing compliance obligations.
- Notifications, acknowledgement, assignment and escalation.
- Audit trail of source retrieval, comparison and review.

A detected publication is not automatically an applicable obligation. Consultation drafts, proposed rules, enacted instruments and effective requirements must be distinguished. Monitoring coverage and source failures must be visible; absence of an alert is not proof that no regulatory change occurred.

## 11. Gap analysis and compliance assessment

A compliance assessment must define the assessed entity, activity, asset/product scope, jurisdiction, reference date, approved requirements and evidence cut-off date.

Proposed assessment states:
- `NOT_ASSESSED`
- `EVIDENCE_REQUESTED`
- `UNDER_REVIEW`
- `SUPPORTED_BY_EVIDENCE`
- `PARTIALLY_SUPPORTED`
- `GAP_IDENTIFIED`
- `NOT_APPLICABLE_REVIEWED`
- `EXCEPTION_REQUESTED`
- `EXCEPTION_APPROVED`
- `BLOCKED_PENDING_EXPERT_REVIEW`

These states describe workflow and evidence coverage, not certification or a universal legal-compliance conclusion. `SUPPORTED_BY_EVIDENCE` means only that the specified evidence was reviewed against the specified control and scope; it does not prove full legal compliance unless the authorised assessment framework explicitly establishes that conclusion.

Each gap should include the linked requirement, missing or inadequate control/evidence, risk rationale, owner, due date, interim measure, escalation path and closure evidence. A gap may only be closed after a documented review of remediation evidence by an authorised person.

## 12. Domain coverage profiles

### 12.1 Road and electric mobility

Potential topics include vehicle type approval, product safety, battery and electrical safety, charging infrastructure, repair and maintenance, end-of-life obligations, environmental requirements, cybersecurity, software updates and data protection. Applicability depends on jurisdiction, vehicle category, economic-operator role and intended activity. AXIS must not claim that an asset or battery is certified based on an AI assessment.

### 12.2 Aviation

Potential topics include airworthiness, aircraft and component certification, continuing airworthiness, maintenance organisation requirements, operational approvals, safety management, aviation cybersecurity and environmental obligations. Requirements must be mapped to the relevant authority, aircraft category, operation and approved maintenance context. AXIS is not an aviation authority or approved maintenance organisation.

### 12.3 Maritime

Potential topics include vessel and equipment certification, flag-state and port-state obligations, safety management, crew and operational requirements, pollution prevention, security, radio/equipment requirements and applicable international instruments as implemented by relevant jurisdictions. AXIS must distinguish binding law, flag-state implementation, port requirements, class rules and voluntary guidance.

### 12.4 Railway

Potential topics include interoperability, rolling-stock and infrastructure authorisation, safety management, maintenance, signalling and communications assurance, accessibility, cybersecurity and environmental obligations. Applicability depends on jurisdiction, network, vehicle, infrastructure manager and railway undertaking. AXIS must not issue statutory authorisations or movement permissions.

### 12.5 Heavy equipment

Potential topics include machinery and product safety, conformity assessment, occupational health and safety, emissions, noise, maintenance, lifting operations, site rules and environmental obligations. Applicability depends on machine category, use, workplace, manufacturer/importer/operator role and jurisdiction.

### 12.6 Public transport

Potential topics include operator licensing, vehicle standards, accessibility, passenger safety, maintenance, service operations, labour, data protection, cybersecurity and procurement requirements. Public procurement and contract obligations must be labelled separately from legislation.

### 12.7 Micromobility

Potential topics include product and battery safety, electrical and charging requirements, road-use classification, operator permits, rental operations, consumer protection, repair and recycling. Definitions and legal treatment vary significantly by jurisdiction and device type.

These profiles are discovery taxonomies, not exhaustive legal registers. Each market launch requires a separately researched and reviewed jurisdiction pack.

## 13. Standards and external frameworks

The platform may catalogue relevant standards and frameworks by identifier, title, publisher, edition, status and lawful reference link. It must not reproduce copyrighted standards text or imply conformity from a keyword match.

For each standard or framework:
- Confirm edition and publication status.
- Identify whether it is mandatory, incorporated by reference, contractually required or voluntary in the given context.
- Record access and licence terms.
- Map only reviewed clauses or requirements where lawful.
- Record deviations, exclusions and interpretation decisions.
- Require competent review for conformity claims.

Standards, legislation, regulator guidance, industry codes and internal policies must remain distinguishable in the data model and user interface.

## 14. AI governance and quality controls

AI-assisted regulatory workflows must include:
- Approved task boundaries and prohibited autonomous conclusions.
- Source-grounded outputs with pinpoint references.
- Clear separation of quotations, paraphrases, summaries and model inferences.
- Retrieval and source-version checks.
- Hallucination and omission evaluation.
- Human review for requirement approval, applicability and consequential status changes.
- Prompt-injection and malicious-document protections.
- Model, prompt, retrieval corpus and policy version logging.
- Confidence limitations and abstention when evidence is insufficient.
- Periodic evaluation across languages and legal drafting styles.
- Correction and appeal mechanisms.

The system must not create fabricated citations, article numbers, deadlines or regulatory obligations. If the source cannot be located or verified, the output must be marked unresolved.

## 15. Security, privacy and information governance

Apply tenant isolation, role- and attribute-based access, strong authentication, encryption in transit and at rest, managed secrets, audit logging and secure integration controls. Restrict access to confidential legal advice, personal data, commercially sensitive evidence and regulator correspondence.

Define lawful purpose, data minimisation, retention, deletion, legal hold, cross-border transfer and data-subject handling for each deployment. Regulatory records may be public while the organisation's evidence, assessment and legal advice remain confidential.

## 16. APIs and integration contracts

Potential interfaces include:
- Regulatory source metadata ingestion.
- Document and version registration.
- Requirement candidate creation and review.
- Applicability assessment.
- Control and evidence mapping.
- Change-event notification.
- Gap and remediation workflow.
- Audit and reporting export.

Each interface requires authentication, authorisation, tenant scope, schema validation, idempotency, rate limits, versioning, audit events and error semantics. No regulator, standards body, data provider or enterprise integration is assumed to exist until access and permission are confirmed.

## 17. Reporting and user-facing presentation

Reports must state:
- Assessed entity, activity, assets and jurisdictions.
- Reference date and assessment scope.
- Sources and source versions reviewed.
- Requirements included and excluded.
- Applicability decisions and reviewers.
- Evidence reviewed and its limitations.
- Control coverage and identified gaps.
- Open questions, exceptions and remediation actions.
- Review and approval status.
- Explicit disclaimer that the report is not a certificate or regulator endorsement unless issued by the competent authority.

Avoid an unexplained single global compliance score. If an aggregate indicator is used, document its method, weighting, scope, missing-data treatment and limitations. Never allow a high score to conceal a critical unresolved requirement.

## 18. Testing and acceptance criteria

Before a controlled pilot, demonstrate:
- Source identity, version and retrieval-date traceability.
- Correct distinction between draft, adopted, effective, amended and repealed material.
- No promotion of AI-extracted candidates to approved requirements without human review.
- Correct jurisdiction, entity-role and asset applicability workflow.
- Handling of conflicting sources, missing text and uncertain translations.
- Accurate links to source locators and prevention of fabricated citations.
- Change detection with visible monitoring failures and human triage.
- Requirement-to-control-to-evidence traceability.
- Correct treatment of expired, superseded and revoked evidence.
- Tenant isolation and access-control enforcement.
- Auditability of reviewer decisions and changes.
- Licence and permission checks for all ingested materials.
- Reporting that does not imply certification or legal approval.
- Security, privacy, resilience and performance tests appropriate to deployment.

Acceptance thresholds and legal interpretation rules must be defined by qualified owners for each jurisdiction and use case; this document does not invent universal thresholds.

## 19. Proposed implementation roadmap

| Phase | Work | Exit evidence |
|---|---|---|
| 0 — Scope | Select one jurisdiction, domain, asset/activity and customer role. | Approved scope, accountable legal/compliance owner and data-rights plan. |
| 1 — Source foundation | Establish source registry, version model and permitted ingestion route. | Verified source catalogue, licence register and source monitoring design. |
| 2 — Workflow foundation | Implement requirement candidates, human review, applicability and control mapping. | Reviewed workflows, role controls and traceability tests. |
| 3 — Evidence & gap pilot | Add evidence registry, assessment and remediation workflow. | Sample assessment with auditable evidence and explicit limitations. |
| 4 — Change intelligence | Implement change detection and impact triage. | Tested change events, source-failure monitoring and reviewer approval. |
| 5 — Controlled pilot | Operate with a qualified customer team in a bounded scope. | Pilot evaluation, legal review and documented user feedback. |
| 6 — Expansion | Add further jurisdictions and domains individually. | Separate source-rights, legal review, testing and acceptance pack per expansion. |

No fixed delivery date or regulatory coverage level is implied. Expansion is conditional on source rights, qualified review and evidence.

## 20. Operational governance and change control

Maintain named owners for sources, jurisdiction packs, requirement interpretations, controls, evidence policies and customer assessments. Changes to legal mappings, applicability rules, extraction models, prompts, source connectors or status semantics require versioning, impact analysis, review and approval.

A new legal publication must not silently rewrite historic assessments. Preserve the version used at the time and create a new assessment or formal reassessment record where necessary. Emergency corrections must be auditable and notify affected owners according to defined procedures.

## 21. Open decisions

Before implementation scope is frozen, determine:
- Initial jurisdiction, domain, asset class and customer role.
- Authoritative source inventory and permitted reuse rights.
- Applicable languages and translation review process.
- Legal/compliance reviewer qualifications and approval authority.
- Requirement granularity and source locator conventions.
- Applicability methodology and conflict resolution process.
- Evidence types, confidentiality and retention requirements.
- Change-monitoring frequency and failure escalation.
- Integration partners and contractual permissions.
- Reporting claims, disclaimers and customer responsibilities.

## 22. Status and limitations

AXIS-REG-001 v1.0 is a proposed architecture and engineering specification. It is not a legal opinion, regulatory interpretation approved by an authority, compliance certificate, conformity assessment, accredited audit, or evidence that regulatory datasets and integrations are implemented. The framework does not establish that any organisation, product, asset or service complies with law. Operational use requires jurisdiction-specific source research, rights-cleared materials, qualified legal and domain review, technical verification and accountable human approval.
