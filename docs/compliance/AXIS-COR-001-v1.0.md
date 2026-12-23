# AXIS Global Mobility Compliance Obligations Register, Regulatory Change Monitoring & Audit Evidence Management Architecture

**Document ID:** AXIS-COR-001  
**Version:** 1.0  
**Status:** Proposed Compliance Governance & Engineering Baseline — Subject to Jurisdictional Legal Review and Validation  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/compliance/AXIS-COR-001-v1.0.md`

---

## 1. Purpose

This document defines a proposed architecture for identifying, recording, assessing, monitoring and evidencing legal, regulatory, contractual, standards-related and policy obligations that may apply to AXIS Global Mobility Intelligence Infrastructure and its customers, suppliers and partners.

It establishes:
- a structured obligations register;
- a repeatable applicability assessment;
- regulatory change monitoring and impact analysis;
- assignment of accountable owners and control owners;
- evidence mapping and audit trail requirements;
- controlled updates to product, engineering, AI, safety, data and operational controls;
- clear separation between regulatory intelligence, legal interpretation, conformity assessment and certification.

The framework applies across seven mobility domains: road and electric mobility, aviation, maritime, railway, heavy equipment, public transport and micromobility.

This is a proposed governance and engineering specification. It is not legal advice, a jurisdictional legal opinion, a compliance audit, a conformity assessment, a certification, a regulator endorsement or proof that AXIS complies with any particular law, regulation or standard.

## 2. Scope and boundaries

The proposed framework covers:
- laws and regulations potentially applicable to AXIS as a software/platform provider;
- obligations arising from customer, supplier, processor, marketplace and integration contracts;
- privacy, cybersecurity, data governance and cross-border data requirements;
- AI, automated decision support and agent governance requirements;
- mobility-domain rules that may affect product functionality or customer workflows;
- product safety, consumer protection, accessibility and digital service obligations where applicable;
- technical standards and voluntary frameworks adopted by contract or policy;
- intellectual property, software licensing, dataset permissions and standards-content rights;
- recordkeeping, audit evidence, retention and notification duties;
- regulatory changes, consultations, guidance and enforcement developments.

The register must distinguish obligations that apply directly to AXIS from obligations that apply to a customer, operator, manufacturer, laboratory, service provider or other regulated actor. AXIS must not represent a customer's legal duty as its own certification or claim to discharge that duty merely by supplying software.

## 3. Core principles

1. **Applicability before assertion:** identify the entity, activity, product, role, territory and trigger before recording an obligation as applicable.
2. **Primary sources first:** use official legislation, regulators, courts and recognised standards bodies where available.
3. **Jurisdiction-specific analysis:** do not assume one country's rule applies globally.
4. **Role clarity:** distinguish controller, processor, manufacturer, operator, service provider, marketplace intermediary and other legal roles only after assessment.
5. **No automatic legal conclusions:** automated tools may detect changes but must not decide legal applicability without accountable review.
6. **Traceability:** every obligation links to source, applicability decision, owner, controls, evidence and review date.
7. **Version control:** preserve historical wording, effective dates and the basis for decisions.
8. **Evidence integrity:** evidence must be authentic, scoped, current and attributable.
9. **Proportionality:** focus on obligations relevant to actual services, markets, users and data flows.
10. **No unsupported claims:** a mapped obligation or documented control is not proof of compliance.
11. **Rights-aware sourcing:** source materials and standards content must be used under permitted access and licence terms.
12. **Change-triggered review:** material legal, product, supplier or operating changes trigger reassessment.

## 4. Governance and responsibilities

| Role | Proposed responsibility |
|---|---|
| Executive Sponsor | approves compliance governance policy and material risk acceptance |
| Compliance Owner | owns register methodology, reporting and review quality |
| Legal Counsel / Qualified Adviser | advises on legal interpretation and applicability where required |
| Regulatory Intelligence Analyst | monitors official sources and records potential changes |
| Product Owner | assesses product functionality and customer-facing implications |
| Engineering Owner | maps obligations to technical requirements and controls |
| Security Owner | manages cybersecurity and security-evidence mappings |
| Privacy Owner | assesses privacy roles, processing, transfer and retention obligations |
| AI Governance Owner | assesses AI-system use, model and agent requirements |
| Safety / Domain Specialist | assesses mobility-domain requirements and safety boundaries |
| Supplier Owner | obtains supplier obligations, attestations and contract evidence |
| Internal / Independent Reviewer | challenges mapping, evidence and closure decisions |

Roles may be combined in a small organisation, but legal interpretation, control implementation and independent review should not be treated as the same activity without documenting the conflict.

### 4.1 Approval authority

- A regulatory intelligence analyst may create a potential-change record but may not independently declare legal applicability.
- The Compliance Owner coordinates assessment and assigns reviewers.
- Qualified legal counsel or a competent jurisdictional adviser reviews material legal interpretation.
- The accountable business or product owner approves operational implementation within delegated authority.
- Executive approval is required for material compliance exceptions, high-impact residual risks or decisions to enter a new regulated market.
- No role may approve an unlawful activity, waive a statutory obligation or create rights to use third-party material that the organisation does not possess.

## 5. Obligation taxonomy

Each record has one primary category and optional secondary tags.

| Code | Category | Illustrative scope |
|---|---|---|
| GOV | Governance | corporate accountability, policies, recordkeeping |
| PRIV | Privacy & personal data | collection, purpose, rights, processing, transfers |
| CYB | Cybersecurity | security controls, incident handling, resilience |
| AI | AI & automated systems | AI system obligations, transparency, oversight |
| MOB | Mobility domain | vehicle, aviation, maritime, rail and transport rules |
| SAFE | Product safety & hazards | product claims, hazard processes, safety interfaces |
| CON | Consumer & commercial | consumer rights, marketplace, pricing and claims |
| ACC | Accessibility | digital accessibility and inclusive design |
| DATA | Data governance | quality, access, sharing, retention, portability |
| IP | Intellectual property | copyright, database rights, software and standards licences |
| ENV | Environment & sustainability | environmental claims, lifecycle and reporting where applicable |
| SUP | Supplier & outsourcing | subcontractors, cloud and critical third parties |
| CONTRACT | Contractual | customer, supplier, processor and partner commitments |
| RECORD | Records & audit | evidence retention, auditability and notifications |
| TAXFIN | Tax and financial operations | invoicing, payments, financial reporting where applicable |

This taxonomy is an internal classification aid, not an official legal taxonomy.

## 6. Obligations register data model

Each obligation record should contain:

| Field | Description |
|---|---|
| obligation_id | immutable unique identifier |
| title | concise obligation name |
| category | primary taxonomy code |
| jurisdiction | country, state, region or supranational territory |
| issuing_authority | legislature, regulator, court or standards body |
| source_title | official instrument or source title |
| source_reference | official citation or stable identifier |
| source_url | official source URL, where available |
| source_type | legislation, regulation, order, guidance, standard, contract or policy |
| version | edition, amendment or source version |
| publication_date | source publication date |
| effective_date | date obligation becomes effective, if known |
| transition_deadline | applicable transition or implementation date |
| repeal_or_expiry_date | if applicable |
| applicability_status | potential, applicable, not applicable, under review, superseded |
| applicability_rationale | documented reasoning and facts relied upon |
| regulated_role | assessed role of AXIS or relevant party |
| affected_entity | legal entity, customer type or supplier |
| affected_product | service, feature, workflow or integration |
| affected_domain | one or more mobility domains |
| obligation_summary | concise plain-language summary |
| authoritative_text_ref | lawful reference to authoritative source |
| accountable_owner | responsible obligation owner |
| control_owner | responsible control operator |
| linked_controls | control identifiers |
| linked_requirements | engineering/product requirement identifiers |
| evidence_refs | evidence references and locations |
| assessment_status | not assessed, in progress, reviewed, approved |
| compliance_status | not assessed, designed, implemented, tested, gap, not applicable |
| gap_description | known deficiency or uncertainty |
| remediation_actions | owner, due date and acceptance criteria |
| last_reviewed_at | latest review timestamp |
| next_review_date | scheduled reassessment |
| change_event_refs | related regulatory change records |
| decision_refs | legal and governance approvals |
| record_version | immutable version number |

The register must preserve historical versions. Superseded obligations remain available for audit and historical decision reconstruction.

## 7. Applicability assessment methodology

An obligation must not be labelled applicable solely because it mentions mobility, software, batteries, AI, data or a country where a customer is located.

For each candidate obligation, assess:

1. **Entity:** which legal entity performs the activity?
2. **Territory:** where is the entity established, service offered, activity conducted or person affected?
3. **Role:** what legal or contractual role does the entity perform?
4. **Activity:** what processing, service, product or transaction occurs?
5. **Product scope:** which feature, workflow, data flow or integration is in scope?
6. **Trigger:** what condition makes the rule relevant?
7. **Exemptions and thresholds:** do thresholds, exclusions or exemptions apply?
8. **Effective date:** is the requirement currently in force or subject to transition?
9. **Evidence:** what official source and factual assumptions support the decision?
10. **Reviewer:** who is competent to approve the assessment?

### 7.1 Applicability outcomes

| Status | Meaning |
|---|---|
| Potential | credible candidate; assessment not complete |
| Under review | facts or legal interpretation are being checked |
| Applicable | reviewed and approved as applying to the defined scope |
| Not applicable | reviewed with documented rationale and review trigger |
| Superseded | replaced or repealed; retained for history |
| Uncertain | insufficient facts or unresolved interpretation; escalate |

An uncertain or potential obligation must not be presented as a confirmed legal requirement. Equally, uncertainty must not be treated as permission to ignore a potentially material obligation.

### 7.2 Not-applicable decisions

A not-applicable decision requires:
- the scope and facts assessed;
- relevant source and version;
- reason the trigger is not met or an exclusion applies;
- reviewer and approval date;
- assumptions and limitations;
- reassessment triggers, such as new territory, customer type, data use or product functionality.

## 8. Compliance status and control maturity

Compliance status must distinguish design, implementation and operating effectiveness.

| Status | Meaning |
|---|---|
| Not assessed | no documented assessment |
| Gap identified | requirement or control deficiency identified |
| Designed | control design documented |
| Implemented | control placed into operation |
| Operating — untested | operation evidenced, effectiveness test incomplete |
| Tested — effective | defined test passed for stated scope and period |
| Partially effective | some requirements met; material gaps remain |
| Ineffective | control failed or does not meet requirement |
| Not applicable | approved applicability decision supports exclusion |
| Evidence insufficient | available records do not support a conclusion |

A control marked implemented is not automatically compliant. Compliance conclusions require the obligation, scope, evidence, test criteria, period and reviewer to be explicit.

## 9. Regulatory change monitoring architecture

The proposed change-monitoring process should use authoritative sources and maintain provenance for every alert.

### 9.1 Source hierarchy

Prioritise:
1. official legislation and government gazettes;
2. official regulator and supervisory authority publications;
3. court judgments and official decisions;
4. recognised standards-body catalogues and official publications;
5. official consultations, policy statements and implementation guidance;
6. qualified legal or technical analysis as secondary interpretation;
7. reputable news and industry sources as discovery signals only.

Search engines, newsletters and third-party summaries may identify a potential development but should not be the sole evidence for an applicability or legal conclusion.

### 9.2 Source registry

Maintain a registry of:
- issuing authority and jurisdiction;
- official source name and URL;
- source type and publication channel;
- topics and product domains covered;
- monitoring method and permitted access;
- last successful check;
- expected publication cadence, if known;
- source reliability and known limitations;
- responsible analyst;
- access, copyright and reuse restrictions.

Do not scrape or republish restricted source content in breach of terms. Store permitted metadata, citations and concise summaries where full-text rights are not available.

### 9.3 Monitoring cycle

1. Retrieve or review the official source.
2. Record retrieval time and source identifier.
3. Compare against the previously reviewed version.
4. Detect potential new instrument, amendment, correction, guidance or repeal.
5. Create a regulatory change event.
6. Verify the event against the authoritative publication.
7. Classify affected jurisdictions, roles, products and domains.
8. Assign an impact assessment owner.
9. Obtain legal or specialist review where required.
10. Create or update obligation records.
11. Map changes to controls, requirements, contracts and evidence.
12. Approve and schedule implementation actions.
13. Verify implementation and close the change event with evidence.

### 9.4 Change-event fields

Each event should record:
- change_event_id;
- source and jurisdiction;
- publication and retrieval timestamps;
- change type;
- prior and new versions;
- summary of change;
- affected obligations and products;
- potential impact and urgency;
- assessment owner and reviewer;
- effective and transition dates;
- implementation actions and due dates;
- legal review status;
- closure evidence and decision.

## 10. Regulatory impact assessment

For each verified change, assess:
- legal entity and territorial reach;
- affected product surfaces and mobility domains;
- affected customer categories and contractual roles;
- data categories, processing purposes and transfers;
- AI models, agents and automated workflows;
- safety and human-oversight implications;
- technical architecture and security controls;
- customer terms, privacy notices and marketing claims;
- supplier and subprocessor obligations;
- evidence, retention, reporting and audit requirements;
- delivery cost, resources and implementation deadline.

### 10.1 Impact rating

| Rating | Guidance | Response |
|---|---|---|
| Critical | immediate material legal, safety or customer exposure | executive escalation and urgent containment/decision |
| High | significant product, control or contractual change | accountable owner, funded plan and tracked deadline |
| Moderate | defined process, documentation or control update | planned remediation and review |
| Low | limited clarification or administrative update | routine controlled update |
| Informational | no current product impact identified | retain rationale and monitor triggers |

The rating is a prioritisation aid. It does not determine legal significance or replace advice from qualified counsel.

## 11. Mapping obligations to product and controls

Every applicable obligation should map through a traceable chain:

**Authoritative source → obligation record → applicability decision → control objective → product/engineering requirement → implementation → test → evidence → review/approval.**

Where one obligation affects multiple products, create explicit mappings rather than copying inconsistent summaries. Where a control supports multiple obligations, retain each relationship and the distinct test criteria.

### 11.1 Product surfaces

Assess relevance to:
- Battery AI App;
- Garage & Technician OS;
- Fleet & Enterprise OS;
- Marketplace;
- Passport & Compliance Console;
- Energy & Critical Power;
- Testing Network;
- Intelligence API & Developer Platform.

### 11.2 Shared platform controls

Map obligations to shared capabilities such as:
- identity, authentication and tenant authorisation;
- API gateway and integration security;
- data architecture, lineage and retention;
- evidence registry and verification workflow;
- AI runtime, model registry and agent permissions;
- security monitoring and incident response;
- customer support and complaint handling;
- supplier onboarding and contract management;
- backup, disaster recovery and operational resilience.

The existence of a shared control does not prove it meets every obligation. Each mapping needs scope-specific criteria and evidence.

## 12. Mobility-domain applicability overlays

The framework must support domain-specific legal and technical review without assuming that a general platform obligation is equivalent to a domain approval.

| Domain | Potential obligation themes | Required assessment boundary |
|---|---|---|
| Road and electric mobility | vehicle data, battery information, repair/inspection workflows, consumer and product claims | distinguish software advice from manufacturer, repairer and statutory duties |
| Aviation | aviation safety, airworthiness records, maintenance data and operator responsibilities | no claim of airworthiness approval or replacement of authorised aviation processes |
| Maritime | vessel operations, safety records, environmental and port-related requirements | assess vessel, flag, operator, route and service role separately |
| Railway | rail safety, maintenance records, interoperability and infrastructure interfaces | do not imply authority over signalling, train control or statutory safety systems |
| Heavy equipment | machinery safety, maintenance, workplace and operator obligations | assess equipment type, use environment and responsible operator |
| Public transport | operator duties, passenger rights, accessibility, procurement and service continuity | distinguish platform functions from transport operator obligations |
| Micromobility | local vehicle classification, charging, consumer, product and public-space rules | assess each jurisdiction and device category |

This table is an assessment guide, not a statement that any listed legal requirement applies to every AXIS product or market.

## 13. Privacy and data-protection obligations

For each processing activity, record:
- controller, processor or other assessed role;
- purposes and lawful basis where applicable;
- data categories and data subjects;
- source and collection method;
- recipients and subprocessors;
- international transfers and safeguards;
- retention and deletion schedule;
- security controls;
- data-subject rights workflow;
- privacy notice and contract references;
- impact assessment and consultation requirements, where applicable;
- breach detection, escalation and notification assessment.

Role allocation must be based on actual facts and contracts, not a generic platform label. Privacy notices, processor agreements and transfer arrangements require jurisdiction-specific review.

## 14. AI and automated-system obligations

For each AI-enabled capability, maintain:
- intended purpose and prohibited uses;
- system and model identity/version;
- deployment territory and user group;
- provider, deployer and other assessed roles;
- autonomy and impact classification;
- data provenance and licence records;
- evaluation, robustness and monitoring evidence;
- human oversight and escalation;
- transparency and user communication requirements;
- logging and recordkeeping controls;
- incident and change procedures;
- fallback and disablement process.

Do not infer that every AI law applies to every AXIS feature. Determine applicability by territory, system type, role, use case, risk category, exemptions and effective date. Automated regulatory alerts must not autonomously certify an AI system as compliant.

## 15. Safety, product and conformity boundaries

Where a product or workflow may affect safety-related decisions:
- identify the actual manufacturer, operator, service provider and responsible authority;
- document intended use and foreseeable misuse;
- maintain hazard analysis and safety-case links;
- identify applicable conformity assessment or statutory process, if any;
- distinguish advice, estimation, prediction, verification and approval;
- retain source, version, uncertainty and human-review evidence;
- escalate suspected safety incidents through approved procedures.

AXIS does not become a manufacturer, accredited laboratory, notified body, statutory inspector or safety authority merely by recording evidence or providing intelligence. No certification or conformity claim may be generated without the relevant authority, process and evidence.

## 16. Standards and technical-framework management

Standards and frameworks may be:
- legally incorporated by reference;
- contractually required;
- voluntarily adopted as internal engineering guidance;
- used as an assessment benchmark;
- referenced for interoperability.

Record which status applies. A standard is not automatically law merely because it is recognised or widely used. Determine the applicable edition, amendments, scope and transition rules.

Standards documents may be copyrighted or subject to licence restrictions. Do not copy, store, redistribute, embed or generate derivative content from standards unless the intended use is permitted. Prefer permitted citations, metadata and original requirement mappings. Obtain appropriate access or written permission where needed.

## 17. Intellectual property, datasets and software licences

Maintain a rights and licence register for:
- third-party datasets and APIs;
- source code and dependencies;
- AI models and model weights;
- training, evaluation and retrieval corpora;
- standards and technical publications;
- images, diagrams and documentation;
- partner-provided materials and customer data.

Record rights holder, licence or permission evidence, version, commercial-use permission, attribution, share-alike, redistribution, modification, sublicensing, territory, duration and termination conditions.

Public availability is not permission. If intended commercial use is unclear, exclude the material pending written permission or a suitable licence. Preserve attribution and share-alike requirements. A regulatory obligation to retain evidence does not itself grant copyright or database rights to reproduce the source material.

## 18. Contracts, suppliers and customer obligations

Map contractual obligations separately from statutory duties. Record:
- contract and clause reference;
- parties and effective term;
- service and data scope;
- security and privacy commitments;
- service levels and support commitments;
- audit and evidence rights;
- breach and incident notification timelines;
- subcontracting restrictions;
- data location and transfer requirements;
- retention, return and deletion duties;
- business continuity and exit obligations;
- liability, indemnity and insurance provisions;
- renewal, termination and change controls.

Do not convert a proposed product capability into a contractual commitment without approval. Supplier certifications or attestations must be checked for scope, period, issuing body and exclusions.

## 19. Audit evidence management

### 19.1 Evidence record

Each evidence item should include:
- evidence_id;
- title and evidence type;
- linked obligation, control and requirement IDs;
- source system and originating party;
- creator or custodian;
- creation and capture timestamps;
- applicable period;
- system/product/version and environment;
- method and test procedure;
- result and reviewer;
- integrity hash or signature where appropriate;
- access classification and tenant scope;
- retention and legal-hold status;
- licence, permission and disclosure restrictions;
- supersession and related evidence references.

### 19.2 Evidence quality

Evidence should be:
- **Authentic:** origin and custodian are identifiable.
- **Relevant:** it addresses the specific obligation and scope.
- **Current:** its period and version are appropriate.
- **Complete:** material exclusions and limitations are disclosed.
- **Reliable:** method and source are credible.
- **Traceable:** linked to requirement, control, decision and review.
- **Protected:** access, integrity and retention are controlled.

A policy document proves that a policy was documented, not that it operated effectively. A screenshot may show a configuration at one moment but not prove continuous operation. A supplier certificate only supports claims within its verified scope and validity period.

### 19.3 Evidence lifecycle

1. Define evidence need and acceptance criteria.
2. Identify lawful source and collection authority.
3. Capture evidence with provenance metadata.
4. Validate integrity and completeness.
5. Link to obligations and controls.
6. Review and approve within assigned authority.
7. Store with access and retention controls.
8. Revalidate on expiry, change or audit request.
9. Supersede or dispose under approved retention and legal-hold rules.

## 20. Audit and assessment workflow

A future audit or compliance assessment should:
1. define purpose, scope, period and criteria;
2. identify applicable obligations and exclusions;
3. confirm reviewer competence and independence;
4. select evidence and samples using documented rationale;
5. test control design and operating effectiveness separately;
6. record findings, facts and limitations;
7. classify gaps and assign owners;
8. agree corrective actions and due dates;
9. verify remediation with fresh evidence;
10. issue a report that clearly states scope and assurance level.

Internal self-assessment must not be described as independent certification. External review must identify the reviewer, competence, criteria, period, scope and exclusions.

## 21. Non-compliance, exceptions and remediation

A gap record should include:
- linked obligation and affected scope;
- description and discovery source;
- actual or potential impact;
- immediate containment;
- legal, privacy, safety and customer escalation;
- root cause;
- corrective and preventive actions;
- accountable owner and due date;
- interim compensating controls;
- evidence of remediation;
- independent or second-person verification;
- closure approval and residual risk.

Exceptions must not waive legal obligations. Where a requirement cannot be met, obtain qualified advice, assess lawful alternatives, restrict affected processing or functionality where necessary, and escalate to authorised leadership. Do not mark an obligation compliant because a remediation plan exists.

## 22. Regulatory notifications and external communications

Maintain a notification decision process that identifies:
- event type and threshold;
- affected jurisdiction and authority;
- applicable notification deadline;
- responsible decision-maker;
- legal and privacy review;
- required content and evidence;
- customer, supplier and partner communications;
- submission channel and acknowledgement;
- follow-up and record retention.

Notification duties and deadlines vary. Do not hard-code a universal time limit. The applicable rule must be identified and confirmed for the specific entity, event, territory and role.

External claims such as “compliant”, “certified”, “approved”, “verified” or “regulator recognised” require prior review and evidence. Marketing language must not overstate the meaning of a standards mapping, internal checklist or supplier attestation.

## 23. Technology architecture and automation controls

A future compliance management capability may include:
- obligations register API and controlled schema;
- official-source registry;
- regulatory change event pipeline;
- version comparison and alert workflow;
- applicability assessment workflow;
- legal review and approval routing;
- control and requirement mapping;
- evidence registry integration;
- audit trail and reporting;
- role-based and tenant-aware access;
- retention, legal hold and export controls.

### 23.1 AI-assisted regulatory intelligence

AI may assist with discovery, summarisation, comparison, classification suggestions and drafting impact questions. Controls must include:
- source URL and publication metadata retained;
- original source accessible to authorised reviewers;
- generated summaries labelled as machine-assisted;
- citations checked against source text;
- no autonomous legal applicability decision;
- no automatic compliance status change;
- human approval for obligation creation, interpretation and closure;
- versioned prompts, models and evaluation evidence;
- prompt-injection and untrusted-source protections;
- no ingestion or reproduction of restricted content without rights.

AI-generated text must not be treated as legal advice or authoritative source material.

## 24. Reporting and key compliance indicators

Proposed indicators include:
- applicable obligations without an accountable owner;
- obligations past review date;
- regulatory changes awaiting impact assessment;
- high-impact changes without funded remediation;
- controls with insufficient or expired evidence;
- overdue remediation actions;
- unresolved applicability decisions;
- supplier obligations without current evidence;
- AI capabilities lacking current jurisdictional assessment;
- unresolved licensing and data-rights gaps;
- audit findings recurring after closure;
- notifications awaiting authorised decision.

Each indicator requires a defined calculation, source, owner, review frequency, threshold and limitation. Do not publish compliance percentages unless the denominator, applicability method, evidence status and measurement period are clear.

## 25. Implementation roadmap

### Phase A — Establish governance
- approve policy, roles and approval authority;
- define jurisdictions and initial product scope;
- approve taxonomy, status model and evidence rules;
- appoint owners and legal review arrangements.

### Phase B — Build the baseline register
- inventory legal entities, products, activities and data flows;
- identify candidate obligations from official sources;
- record source versions and applicability questions;
- assess the highest-priority privacy, cyber, AI, safety and contractual obligations.

### Phase C — Map controls and evidence
- map applicable obligations to product and engineering controls;
- link requirements, tests, evidence and owners;
- create gap and remediation workflows;
- establish supplier and customer contract mappings.

### Phase D — Establish change monitoring
- configure permitted official-source monitoring;
- validate change alerts against authoritative publications;
- implement impact assessment and approval routing;
- test evidence and audit exports.

### Phase E — Validate and operate
- conduct legal and specialist review of priority mappings;
- test evidence quality and audit traceability;
- exercise regulatory-change scenarios;
- review stale obligations and overdue actions;
- improve based on audit findings and product changes.

No phase is complete solely because this specification exists.

## 26. Proposed acceptance criteria

The following 40 criteria define future implementation acceptance conditions. They are not claims of current completion.

1. A compliance governance policy is approved by authorised leadership.
2. Each obligation has a unique, immutable identifier.
3. Each obligation identifies its jurisdiction and issuing authority.
4. Official source references and versions are retained.
5. Publication, effective and transition dates are separately represented.
6. Applicability decisions record entity, territory, role, activity and trigger.
7. Potential and uncertain obligations are not presented as confirmed requirements.
8. Not-applicable decisions include rationale, reviewer and reassessment triggers.
9. Applicable obligations have accountable owners.
10. Material legal interpretations receive qualified review.
11. Compliance status distinguishes design, implementation and operating effectiveness.
12. Planned controls do not count as implemented controls.
13. Controls map to specific obligations and product scope.
14. Product and mobility-domain mappings are version-controlled.
15. Regulatory source records identify official or secondary status.
16. Change alerts are verified against authoritative publications.
17. Regulatory change events have owners, impact assessments and due dates.
18. Legal effective and transition dates trigger controlled review.
19. AI-assisted summaries retain source citations and human approval.
20. Automated systems cannot independently declare legal applicability or compliance.
21. Privacy assessments record processing purpose, role, data and transfer scope.
22. AI-system records include intended use, role, oversight and evaluation evidence.
23. Safety-related obligations link to domain-specific hazard and safety reviews.
24. Standards are classified as legal, contractual or voluntary references.
25. Standards and third-party content are used only under permitted rights.
26. Dataset, software and model licence evidence is recorded.
27. Unclear commercial-use rights block the affected material from use.
28. Contractual duties are distinguished from statutory obligations.
29. Supplier evidence includes scope, period and issuing party.
30. Evidence records include provenance, timestamp, scope and custodian.
31. Evidence integrity and access controls are implemented.
32. Retention, deletion and legal-hold rules apply to evidence records.
33. Audit tests distinguish control design from operating effectiveness.
34. Findings have owners, due dates and verified closure evidence.
35. Notification decisions identify the applicable jurisdictional rule and deadline.
36. External compliance claims require evidence and approval.
37. Compliance indicators have defined sources, denominators and limitations.
38. Material product, supplier and jurisdiction changes trigger reassessment.
39. Historical obligation and decision versions remain auditable.
40. Independent or qualified review is completed for the defined high-priority scope before assurance claims are made.

## 27. Required evidence pack

The operating framework should retain:
- approved compliance policy and role matrix;
- jurisdiction and product-scope inventory;
- obligations register and source references;
- applicability assessments and legal review records;
- regulatory change events and impact assessments;
- obligation-to-control and requirement mappings;
- control descriptions, tests and results;
- evidence provenance and integrity records;
- supplier, customer and processor contract mappings;
- licence and permission register;
- privacy, AI and safety assessments;
- audit plans, findings and remediation records;
- notification decisions and acknowledgements;
- exception and executive approval records;
- periodic review minutes and change history.

Evidence must be lawfully obtained, appropriately protected and limited to the claims it supports.

## 28. Open decisions and dependencies

The following require formal resolution:
- initial jurisdictions and market-entry sequence;
- legal entities and operating roles in each market;
- qualified legal advisers and review budget;
- authoritative source catalogue and permitted monitoring methods;
- applicable product and mobility-domain scope;
- internal compliance ownership and committee structure;
- evidence repository and retention architecture;
- standards access and licence arrangements;
- regulatory-change service levels and prioritisation;
- notification decision authority and contact register;
- independent assurance scope and schedule;
- compliance reporting thresholds and management appetite.

Record each decision with owner, date, rationale, affected documents, assumptions and review trigger.

## 29. Explicit limitations and assurance statement

This document defines a proposed compliance obligations, regulatory change and evidence-management architecture. It does not identify every law applicable to AXIS, determine the legal status of any product, certify compliance, establish that any regulator has approved AXIS, or prove that controls are implemented or effective.

Applicability depends on facts including legal entity, territory, role, activity, product, data, customer and effective date. Legal interpretations and high-impact decisions require competent jurisdictional advice. Standards mappings and internal assessments are not certifications.

No regulatory change monitoring service, automated legal analysis, audit programme or evidence repository is asserted to be operational. No compliance percentage or certification claim is made.

All third-party source material, standards, datasets, code, models and content must be accessed and used under permissions and licences that allow the intended use, including commercial use where relevant. Public availability is not permission. Where rights are unclear, exclude the material pending written permission or a suitable licence.

## 30. Document control

| Field | Value |
|---|---|
| Document ID | AXIS-COR-001 |
| Version | 1.0 |
| Status | Proposed Compliance Governance & Engineering Baseline — Subject to Review and Validation |
| Owner | Axis Ledger Lab Ltd |
| Review trigger | Legal or regulatory change, new jurisdiction, product or supplier change, incident, audit finding, scheduled review |
| Related document | AXIS-REG-001 — Regulatory Intelligence & Compliance |
| Related document | AXIS-ERM-001 — Enterprise Risk Management Architecture |
| Related document | AXIS-BCDR-001 — Business Continuity, Disaster Recovery & Operational Resilience Architecture |
| Related document | AXIS-EV-001 — Evidence & Verification Infrastructure Architecture |
| Related document | AXIS-DG-001 — Data Governance Architecture |
| Related document | AXIS-AIG-001 — AI Governance Architecture |
| Related document | AXIS-CSIM-001 — Customer Support, Service Desk & Incident Management Architecture |

**End of document.**
