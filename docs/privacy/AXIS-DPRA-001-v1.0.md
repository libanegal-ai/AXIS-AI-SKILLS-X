# AXIS Global Mobility Data Privacy, Protection, Consent & Data Subject Rights Architecture

**Document ID:** AXIS-DPRA-001  
**Version:** 1.0  
**Status:** Proposed Privacy & Engineering Baseline — Subject to Jurisdictional Legal Review, DPIA Where Required, Security Review and Validation  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/privacy/AXIS-DPRA-001-v1.0.md`

---

## 1. Purpose

This document defines a proposed privacy and personal-data protection architecture for AXIS Global Mobility Intelligence Infrastructure. It establishes governance and technical requirements for data inventory, purpose limitation, lawful processing, transparency, consent where appropriate, individual rights, retention, deletion, data sharing, international transfers, privacy incidents and privacy-by-design.

The architecture is intended to support the platform's seven mobility domains:
1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

It covers personal data that may arise from customer accounts, employees, drivers, passengers, technicians, fleet operators, suppliers, marketplace participants, support interactions, connected devices and mobility-related records.

This is a proposed engineering and governance baseline. It is not legal advice, a Data Protection Impact Assessment (DPIA), a privacy audit, a regulator approval, a certification or proof that AXIS currently processes data or complies with a particular privacy law.

## 2. Scope and privacy boundaries

The framework applies to:
- account and identity information;
- contact, billing and subscription records;
- user roles, permissions and authentication events;
- driver, passenger, technician and operator information where identifiable;
- vehicle, battery, equipment and mobility telemetry where linked or linkable to a person;
- location, route, journey, geospatial and device identifiers;
- diagnostic, maintenance, testing, service and lifecycle records;
- customer support messages, attachments and complaint records;
- marketplace, provider, quote, transaction and review records;
- AI prompts, outputs, feedback, evaluation and audit events where personal data is included;
- photographs, video, audio, documents and other uploaded evidence;
- supplier, partner and integration contact records;
- security, fraud prevention and incident investigation records.

Not all mobility data is personal data in every context. Data may become personal data where it identifies, relates to, or can reasonably be linked to an individual, directly or indirectly. Pseudonymised data remains personal data where re-identification remains reasonably possible. Truly anonymous data must not be assumed anonymous merely because direct identifiers were removed.

### 2.1 Product boundary

AXIS is an intelligence, integration and workflow layer. It must not collect personal data merely because a sensor, vehicle or integration makes it technically available. Data collection must be necessary, proportionate, purpose-defined and supported by an appropriate legal basis and authority.

AXIS must not replace statutory privacy rights, customer responsibilities, manufacturer obligations, operator duties or professional judgement. Product design must support customer and individual rights without claiming that software alone resolves every legal obligation.

## 3. Privacy principles

1. Lawfulness, fairness and transparency.
2. Purpose limitation and compatible further-use assessment.
3. Data minimisation and necessity.
4. Accuracy and correction.
5. Storage limitation and controlled retention.
6. Integrity, confidentiality and availability.
7. Accountability and demonstrable governance.
8. Privacy by design and by default.
9. Least privilege and tenant isolation.
10. Data subject rights and accessible request handling.
11. Protection of children and vulnerable individuals where relevant.
12. Responsible handling of sensitive and high-impact data.
13. Clear controller, processor and recipient roles.
14. Lawful international transfer and onward-transfer controls.
15. Evidence-based privacy claims and no unsupported assurance.

## 4. Governance roles and accountability

Privacy roles must be assessed from actual decisions, purposes, means, contracts and applicable law. A product label or standard contract clause alone does not determine whether an organisation is a controller, joint controller, processor or another regulated role.

| Role | Proposed responsibility |
|---|---|
| Executive Sponsor | approves privacy policy, resources and material risk decisions |
| Privacy Lead | coordinates privacy governance, rights workflow and privacy risk |
| Legal Counsel / Qualified Adviser | advises on jurisdiction-specific legal interpretation |
| Product Owner | defines product purpose, data needs and user-facing transparency |
| Data Owner | accountable for defined data domain and quality |
| Data Steward | maintains data definitions, lineage, classification and retention metadata |
| Security Lead | implements and tests confidentiality, integrity and access controls |
| Engineering Owner | implements privacy requirements in services, APIs and user interfaces |
| AI Governance Owner | oversees personal data in models, prompts, retrieval and AI workflows |
| Customer / Tenant Administrator | performs authorised tenant-level administration and request coordination |
| Supplier Owner | manages processor, subprocessor and data-sharing due diligence |
| Rights Request Coordinator | tracks identity checks, deadlines, decisions and responses |
| Independent Reviewer | challenges high-impact assessments and control evidence |

Where a Data Protection Officer or equivalent role is legally required, appointment, independence, resources and reporting lines must be determined through jurisdiction-specific legal review. This document does not assert that such an appointment has occurred.

## 5. Data inventory and classification

### 5.1 Data inventory requirements

Every personal-data processing activity must have a record containing:
- processing_activity_id;
- business purpose and intended outcome;
- product surface and service;
- legal entity and assessed controller/processor role;
- data subjects and affected groups;
- personal-data categories;
- sensitive or special-category data assessment, where relevant;
- data sources and collection method;
- purpose and legal basis assessment;
- recipients, processors and subprocessors;
- locations, hosting and transfer destinations;
- retention rule and deletion method;
- security controls and access groups;
- privacy notice and contract references;
- automated decision or profiling involvement;
- DPIA screening and assessment references;
- accountable owner and review date.

The inventory must include collection, use, storage, access, inference, sharing, export, archival and deletion. Shadow processing, manual spreadsheets, support exports and AI prompts must not be excluded merely because they are outside the primary database.

### 5.2 Data classification

| Classification | Description | Minimum handling |
|---|---|---|
| PUBLIC | approved for public release | integrity and publication approval |
| INTERNAL | routine non-public business data | authenticated access and controlled sharing |
| CONFIDENTIAL | customer, commercial or operationally sensitive data | least privilege, encryption and audit |
| PERSONAL | information relating to an identifiable individual | purpose, rights, retention and access controls |
| SENSITIVE-PERSONAL | data requiring enhanced protection under applicable law or risk | restricted access, enhanced safeguards and review |
| RESTRICTED | high-impact credentials, security secrets or especially sensitive evidence | tightly scoped access, strong monitoring and controlled handling |

Classification labels are internal handling categories. They do not automatically correspond to legal categories such as special-category data, criminal-offence data or regulated health information.

### 5.3 Mobility data examples

Potential personal or linkable data include:
- driver or technician identity associated with a vehicle record;
- journey, location or route history associated with a user;
- vehicle registration or device identifiers linked to an individual;
- charging and usage patterns;
- passenger booking or accessibility information;
- service notes containing names or contact details;
- images or recordings showing identifiable people;
- workplace or fleet performance metrics linked to employees;
- device telemetry correlated with an account or household.

Collect only the fields required for a specified and documented purpose.

## 6. Purpose limitation and lawful basis

Before processing personal data, the responsible entity must document:
1. the precise purpose;
2. why the data is necessary;
3. the applicable legal basis or other authority;
4. the data subjects and categories affected;
5. whether less intrusive alternatives exist;
6. recipients and retention;
7. user-facing transparency;
8. any compatibility assessment for further use.

Potential legal bases differ by jurisdiction and may include consent, contract necessity, legal obligation, vital interests, public task or legitimate interests. These are examples, not a conclusion that any particular basis applies to AXIS.

Do not use consent as a universal substitute for determining the correct legal basis. Where consent is relied upon, it must meet the applicable requirements, including being appropriately informed, specific, freely given where required, unambiguous, recorded and withdrawable.

### 6.1 Purpose registry

A future purpose registry should contain:
- purpose_id and plain-language description;
- service and feature;
- data categories and data subjects;
- legal entity and role;
- assessed legal basis;
- necessity and proportionality rationale;
- recipients and transfer destinations;
- retention schedule;
- privacy notice version;
- consent requirement and status, if applicable;
- approval and review history.

A new purpose, materially changed feature, new data category, new recipient or new AI use must trigger privacy review before deployment.

## 7. Transparency and privacy notices

Privacy information must be accurate, accessible, understandable and appropriate to the audience and jurisdiction. Provide layered notices at or before the relevant collection point where required.

Notices should explain, as applicable:
- identity and contact details of the responsible entity;
- assessed controller or other relevant role;
- purposes and legal bases;
- categories and sources of data;
- whether provision is required and consequences of not providing it;
- recipients and categories of recipient;
- international transfers and safeguards;
- retention periods or criteria;
- individual rights and how to exercise them;
- consent withdrawal process where consent is used;
- complaint rights and supervisory authority information where required;
- profiling and automated decision-making, including meaningful information where legally required;
- material AI use and human-review arrangements;
- relevant security and contact channels without exposing exploitable details.

A generic privacy policy is not a substitute for contextual notices. The product must link the notice version presented to the relevant user, tenant, collection event and processing purpose.

## 8. Consent and preference management

### 8.1 Consent design

Where consent is the appropriate legal basis or a specific permission is otherwise required, the consent service should support:
- granular purposes rather than bundled unrelated permissions;
- clear affirmative action where required;
- no preselected optional consent;
- separate consent for distinct purposes where necessary;
- time, source, notice version and user identity/context;
- withdrawal as easy as granting consent;
- propagation of withdrawal to downstream systems;
- proof of the consent state at the time of processing;
- expiry or re-consent when the purpose or notice materially changes.

Consent must not be used to legitimise processing that lacks a valid basis or to bypass statutory rights.

### 8.2 Preference versus consent

A user preference, notification setting, cookie choice, marketing opt-in and legal consent are not interchangeable. The data model must distinguish:
- legal consent;
- contractual or service preference;
- communication channel preference;
- cookie or tracking choice;
- accessibility setting;
- safety or operational acknowledgement.

A preference toggle must not be represented as proof of legal consent unless the applicable legal requirements are met.

### 8.3 Consent record model

Each consent record should include:
- consent_record_id;
- subject/account reference;
- purpose_id;
- action: granted, refused, withdrawn or expired;
- notice and wording version;
- collection channel and timestamp;
- evidence of affirmative action where required;
- relevant device/session context, minimised;
- withdrawal timestamp and propagation status;
- legal entity and product context;
- audit event reference.

Do not store unnecessary device fingerprints or excessive metadata merely to prove consent.

## 9. Individual rights and request management

The rights workflow must support rights available under applicable law, which may include:
- access;
- rectification;
- erasure;
- restriction;
- portability;
- objection;
- withdrawal of consent;
- review or challenge of certain automated decisions;
- information about processing;
- complaint or appeal routes.

The existence, scope, exceptions and deadlines for each right vary by jurisdiction and context. The system must not promise that every request can always be fulfilled or that every right applies to every data category.

### 9.1 Rights request lifecycle

1. Receive request through supported channels.
2. Create a unique request record and acknowledge receipt where appropriate.
3. Determine the applicable jurisdiction, entity and legal regime.
4. Verify identity proportionately, avoiding excessive identity collection.
5. Clarify scope where necessary without creating unreasonable barriers.
6. Identify relevant tenants, services, data stores and processors.
7. Search using controlled identifiers and lineage.
8. Assess exemptions, third-party rights, legal holds and competing obligations.
9. Obtain legal/privacy review for complex or refused requests.
10. Execute approved action across relevant systems.
11. Verify completion and downstream propagation.
12. Provide a clear response within the applicable legal deadline.
13. Record reasons, evidence, exceptions and appeal route.
14. Close the request only after quality checks.

### 9.2 Rights request data model

Each request should include:
- rights_request_id;
- request type and plain-language description;
- received timestamp and channel;
- subject and verified identity reference;
- relevant legal entity and jurisdiction;
- applicable deadline and extension basis, if permitted;
- requested scope and clarification history;
- affected tenants, services and systems;
- assigned coordinator and reviewers;
- legal-hold and exemption assessment;
- decision and rationale;
- execution tasks and downstream acknowledgements;
- response date and response channel;
- evidence references and closure approval.

## 10. Access, rectification and portability

### 10.1 Access requests

Access workflows should produce an intelligible copy or explanation of personal data within the applicable scope, subject to lawful restrictions and third-party rights. Exports must be authenticated, time-limited, securely delivered and logged.

### 10.2 Rectification

Correction workflows must:
- identify the authoritative source for each field;
- distinguish factual correction from professional or technical disagreement;
- preserve provenance and prior values where retention is lawful and necessary;
- propagate corrections to relevant downstream recipients where required;
- prevent corrected values from being overwritten by stale integrations;
- record who made and approved the change.

### 10.3 Portability

Where a portability right applies, export should use a structured, commonly used and machine-readable format as required by the applicable regime. Do not claim portability for all data or all contexts. Protect other individuals' information and third-party rights.

## 11. Erasure, restriction and deletion architecture

Erasure is not always absolute. Applicable law may provide exceptions, and separate legal, safety, contractual or evidentiary duties may require limited retention. Decisions must be assessed and documented; the platform must not automatically deny or fulfil requests without the required review.

### 11.1 Deletion workflow

1. Verify request and applicable scope.
2. Locate personal data through the data inventory and lineage.
3. identify duplicates, derived records, exports, caches and processors.
4. Assess legal holds, statutory retention, claims, safety evidence and third-party rights.
5. Determine whether erasure, restriction, anonymisation or partial deletion is appropriate.
6. Obtain approval for exceptions and document reasons.
7. Execute deletion or restriction in authoritative stores.
8. Propagate required instructions to processors and recipients.
9. Handle backups under documented backup expiry and restoration controls.
10. Verify completion and prevent deleted data from silently reappearing.
11. Notify the requester as required and retain a minimal decision record.

### 11.2 Deletion states

| State | Meaning |
|---|---|
| REQUESTED | request received |
| IDENTITY_PENDING | proportionate identity verification underway |
| SCOPE_ASSESSMENT | systems and data scope being identified |
| LEGAL_REVIEW | exception, hold or legal issue under review |
| APPROVED | authorised action approved |
| RESTRICTED | processing restricted pending decision |
| DELETION_QUEUED | deletion tasks assigned |
| DELETED | deletion completed in defined live systems |
| BACKUP_EXPIRY_PENDING | residual copies remain in controlled backups until expiry |
| PARTIALLY_FULFILLED | some data retained or action unavailable with reasons |
| REJECTED | request refused on a documented lawful basis |
| CLOSED | response and verification completed |

The state DELETED must never be used to imply immediate removal from immutable backups, legal holds or third-party systems unless that has been verified.

### 11.3 Backup and restore interaction

Deletion records must be designed with AXIS-BCDR-001. Restores must not silently reintroduce data that was lawfully deleted or restricted after the backup was taken. Maintain a protected deletion/restriction replay mechanism or equivalent reconciliation process. It must itself be access-controlled, minimised and retained lawfully.

## 12. Retention, archival and minimisation

Retention periods must be defined by purpose, jurisdiction, contract, legal obligation and operational need. Do not invent a universal retention period for all AXIS data.

Each retention rule should include:
- retention_rule_id;
- data category and purpose;
- legal entity and jurisdiction;
- start event and calculation method;
- retention period or criteria;
- legal/contractual basis;
- archive, deletion or anonymisation action;
- legal-hold override;
- backup treatment;
- owner and approval;
- review date and source.

At the end of the approved retention period, data must be securely deleted or irreversibly anonymised unless a documented lawful exception applies. Archiving is still processing and requires purpose, access and retention controls.

## 13. Data subject identity and account boundaries

The platform must distinguish:
- natural-person identity;
- organisation or tenant identity;
- account membership;
- role and delegated authority;
- vehicle, battery, asset or device identity;
- owner, operator, driver, custodian and service-provider relationships.

A person may be associated with multiple tenants or organisations. A tenant administrator must not automatically gain access to all personal data about a person across other tenants.

Identity verification for rights requests must be proportionate to the risk. Avoid collecting passports, identity documents or biometric data by default. Where stronger verification is necessary, document why, restrict access and define deletion.

## 14. Multi-tenant privacy and segregation

Privacy controls must work across tenant boundaries:
- tenant-scoped data access by default;
- explicit, authorised cross-tenant sharing;
- separate tenant membership and organisation roles;
- tenant-aware search, export and analytics;
- tenant-specific rights request scoping;
- no disclosure of one tenant's records in another tenant's response;
- audit of privileged cross-tenant access;
- tested isolation for APIs, background jobs, caches, search indexes and object storage.

Global identity account operations must be distinguished from tenant-specific personal data. A global credential reset does not grant an administrator global visibility into a user's tenant records. Account recovery, session invalidation and privacy access are separate control paths.

## 15. Data sharing, processors and subprocessors

Before sharing personal data:
1. define the purpose and data scope;
2. identify the receiving legal entity and its role;
3. establish legal basis and authority;
4. assess necessity and minimisation;
5. document contract and data-sharing terms;
6. assess recipient security and privacy controls;
7. define onward sharing and subprocessor rules;
8. define retention, return and deletion;
9. set incident notification and cooperation terms;
10. record transfer and review evidence.

A supplier's certification or marketing statement is not a substitute for due diligence. Contracts must accurately describe actual roles and processing.

## 16. International data transfers and data residency

International transfers require a jurisdiction-specific assessment. Depending on applicable law, requirements may include adequacy decisions, approved contractual safeguards, transfer impact assessments, supplementary measures, local restrictions or other mechanisms.

The transfer register should contain:
- transfer_id;
- exporting and importing entities;
- origin and destination jurisdictions;
- data categories and subjects;
- purpose and frequency;
- recipient and onward recipients;
- transfer mechanism and version;
- assessment and supplementary safeguards;
- security controls;
- approval and review date;
- termination and deletion arrangements.

Do not claim that data is stored in a particular country, region or provider until infrastructure configuration and operational evidence verify it. Data residency, data localisation and international transfer are distinct concepts.

## 17. AI, profiling and automated decision support

AI-related privacy controls must address:
- personal data in prompts, context windows and tool calls;
- retrieval corpora, embeddings and vector indexes;
- model training, fine-tuning and provider retention;
- generated inferences and profiles;
- human review and meaningful challenge;
- data minimisation and redaction;
- model and provider access;
- output logging and retention;
- data-subject rights involving derived data;
- deletion and correction propagation;
- cross-border processing by AI providers.

Do not submit personal or confidential customer data to an AI provider unless the processing is authorised, contractually supported and appropriately disclosed. Verify provider retention, training use, region, subprocessors and deletion terms.

Where legally relevant, assess whether an output constitutes profiling or a decision with legal or similarly significant effects. Provide required information, safeguards, human intervention and challenge routes. AXIS must not claim that a human is meaningfully involved if the reviewer cannot understand, challenge or override the recommendation.

## 18. Privacy impact assessment and privacy-by-design gates

Screen new or materially changed processing for the need for a DPIA or equivalent assessment under applicable law. A full assessment may be required for high-risk processing, large-scale monitoring, sensitive data, vulnerable groups, systematic profiling, novel technology or other legally specified triggers.

A privacy impact assessment should record:
- processing description and purpose;
- necessity and proportionality;
- data subjects and categories;
- legal basis and role assessment;
- risks to individuals;
- security and organisational safeguards;
- residual risk and consultation;
- approval and review triggers.

Release gates should require privacy review for:
- new personal-data categories;
- new purposes or secondary use;
- location or journey tracking;
- new AI model/provider or retrieval corpus;
- new cross-border transfer;
- new marketplace or partner sharing;
- material identity or tenant changes;
- changes to retention, deletion or rights handling.

## 19. Privacy incident and breach management

A privacy incident may include unauthorised access, disclosure, loss, alteration, destruction, unavailability, excessive collection or unlawful processing of personal data.

The response process should:
1. detect and report suspected incidents;
2. contain access or disclosure without destroying evidence;
3. preserve logs and chain of custody;
4. identify affected data, subjects, tenants and jurisdictions;
5. assess likely impact and applicable notification criteria;
6. involve privacy, security, legal and executive owners;
7. notify authorities and affected individuals where required;
8. document decisions, timelines and communications;
9. remediate root causes and verify controls;
10. update risks, DPIAs, notices and supplier records.

Notification thresholds and deadlines vary by jurisdiction and event. Do not hard-code a universal deadline. Use AXIS-CSIM-001 for incident and customer case workflow and AXIS-ERM-001 for enterprise risk escalation.

## 20. Security controls supporting privacy

Privacy depends on effective security. The design should include:
- strong authentication and MFA where appropriate;
- least-privilege RBAC/ABAC;
- tenant isolation and service identity controls;
- encryption in transit and at rest;
- managed keys and controlled rotation;
- secrets management;
- secure logging with minimised personal data;
- tamper-evident audit records;
- vulnerability and patch management;
- secure software supply chain;
- backup protection and restore validation;
- monitoring, alerting and incident response;
- secure export and download controls;
- privacy-aware support and administrator access.

Security design documentation is not evidence that controls are deployed or effective. Validate controls through tests and operational evidence.

## 21. Privacy requirements for product surfaces and mobility domains

### 21.1 Product surfaces

| Surface | Privacy considerations |
|---|---|
| Battery AI App | account data, battery-linked identifiers, service history and diagnostics |
| Garage & Technician OS | technician identity, work orders, customer/vehicle records |
| Fleet & Enterprise OS | driver/employee records, location, utilisation and fleet analytics |
| Marketplace | provider identity, customer enquiries, quotes, transactions and reviews |
| Passport & Compliance Console | ownership/custody records, evidence, personal identifiers |
| Energy & Critical Power | operator accounts, site access and telemetry linked to staff |
| Testing Network | test appointments, personnel, evidence and equipment records |
| Intelligence API & Developer Platform | API identities, logs, customer data flows and developer access |

### 21.2 Domain-specific considerations

| Domain | Potential personal-data context | Design safeguard |
|---|---|---|
| Road and electric mobility | driver identity, vehicle usage, location and battery-linked service data | purpose-specific collection and tenant-scoped access |
| Aviation | crew, technician, passenger and maintenance records | strict role controls and separation of advisory evidence |
| Maritime | crew, passenger, vessel operator and route information | offline data protection and transfer review |
| Railway | staff, passenger, maintenance and operational records | access segregation and safety-system boundary |
| Heavy equipment | operator, worker, contractor and machine telemetry | workforce transparency and proportional monitoring |
| Public transport | passenger, staff, accessibility and journey data | minimise sensitive passenger information and restrict access |
| Micromobility | rider accounts, trip/location data and device identifiers | short, purpose-based retention and transparent tracking |

These examples do not establish that AXIS currently collects these categories or that each category is necessary.

## 22. Data quality, correction and derived information

Personal data used for decisions must be accurate enough for the stated purpose. Controls should:
- record source and timestamp;
- distinguish observed, inferred and user-supplied data;
- show confidence and limitations for derived attributes;
- permit correction of inaccurate source data;
- propagate corrections to dependent outputs where appropriate;
- prevent unsupported inference from being presented as fact;
- document model or rule versions that generated a derived result.

A prediction or score about an identifiable person may itself be personal data. Assess access, correction, objection, retention and explanation requirements for derived records.

## 23. Privacy engineering architecture

A future privacy capability may include:
- data inventory and processing-activity registry;
- purpose and legal-basis registry;
- notice and consent/preference service;
- rights request workflow and case management;
- data discovery and lineage;
- retention and deletion orchestration;
- legal-hold and restriction service;
- transfer and processor register;
- privacy impact assessment workflow;
- evidence and audit trail;
- tenant-aware export and access controls;
- privacy incident integration;
- reporting and data-subject communication.

The privacy service must integrate with identity, data, API, AI, evidence, marketplace, support and BCDR components. It must not become an ungoverned copy of personal data or an independent source of inconsistent identity truth.

## 24. Metrics and operational monitoring

Proposed privacy indicators include:
- processing activities without a current owner;
- overdue privacy reviews;
- rights requests approaching applicable deadlines;
- requests awaiting identity or scope resolution;
- deletion tasks not propagated to processors;
- data stores without retention rules;
- expired or unreviewed consent records where consent is required;
- cross-tenant access exceptions;
- transfers without current assessment;
- suppliers missing required privacy terms;
- AI services with unresolved personal-data retention questions;
- privacy incidents and recurring root causes;
- DPIA actions past due.

Each metric requires a definition, data source, owner, measurement period and limitations. Do not publish privacy compliance percentages without a defensible denominator and verified evidence.

## 25. Implementation roadmap

### Phase A — Discover and govern
- approve privacy policy and roles;
- identify legal entities, initial jurisdictions and product scope;
- inventory personal-data processing and suppliers;
- define classification, purpose and retention standards.

### Phase B — Establish rights and transparency
- draft jurisdiction-appropriate privacy notices;
- define consent and preference distinctions;
- implement rights request intake, verification and case workflow;
- define identity and tenant scoping.

### Phase C — Build technical controls
- implement purpose and retention metadata;
- implement export, correction, restriction and deletion workflows;
- connect processor and transfer records;
- add audit, access and deletion verification.

### Phase D — AI and high-risk processing
- inventory prompts, models, providers and retrieval stores;
- assess profiling and automated decision use;
- screen for DPIAs;
- implement minimisation, redaction, human review and deletion propagation.

### Phase E — Validate and operate
- test rights workflows end-to-end;
- test tenant isolation and backup deletion replay;
- review notices and consent evidence;
- exercise privacy incident response;
- obtain qualified legal and independent review for priority scope.

No phase is complete solely because this specification exists.

## 26. Proposed acceptance criteria

The following 40 criteria define future implementation acceptance conditions. They are not claims of current completion.

1. A privacy governance policy and accountable owners are approved.
2. Personal-data processing activities are inventoried across product surfaces.
3. Each processing activity records purpose, data subjects and data categories.
4. Controller, processor or other relevant roles are assessed from actual facts.
5. Each purpose has a documented necessity and legal-basis assessment.
6. New or changed purposes trigger privacy review.
7. Data classification distinguishes personal, sensitive and restricted information.
8. Data minimisation is applied to collection, prompts, logs and exports.
9. Contextual privacy notices are versioned and linked to collection events.
10. Notice content identifies purposes, recipients, retention and applicable rights.
11. Consent is used only where appropriate and is distinguishable from preferences.
12. Consent records capture wording version, action, timestamp and withdrawal.
13. Consent withdrawal propagates to relevant downstream processing.
14. Rights requests have unique identifiers and auditable lifecycle states.
15. Identity verification for rights requests is proportionate.
16. Rights handling is scoped by jurisdiction, legal entity and tenant.
17. Access exports are secure, authenticated and appropriately limited.
18. Rectification preserves provenance and propagates approved corrections.
19. Portability is implemented only where the applicable right and scope require it.
20. Erasure decisions assess legal holds, exceptions and third-party rights.
21. Deletion is verified across authoritative live systems and relevant processors.
22. Backup restoration cannot silently reintroduce lawfully deleted data.
23. Retention rules have purpose, trigger, period or criteria and owner.
24. Archival and pseudonymisation do not bypass retention and privacy controls.
25. Tenant administrators cannot access unrelated tenants' personal data by default.
26. Privileged cross-tenant access is authorised, logged and reviewed.
27. Data-sharing recipients and subprocessors undergo appropriate due diligence.
28. International transfers have documented jurisdictional assessments and safeguards.
29. AI providers and models have reviewed personal-data retention and training terms.
30. AI profiling and significant decision workflows have appropriate transparency and safeguards.
31. New high-risk processing is screened for a DPIA or equivalent assessment.
32. Privacy incidents link to security, legal, customer and risk escalation workflows.
33. Privacy indicators have defined sources, owners and measurement limitations.
34. Personal data in logs, analytics and support exports is minimised and protected.
35. Data lineage supports discovery, correction, restriction and deletion.
36. Derived personal data is assessed for accuracy, rights and retention.
37. Privacy requirements are included in product and release acceptance gates.
38. Rights, deletion, tenant-isolation and restore-reconciliation tests are documented and passed for defined scope.
39. Privacy claims and external statements are approved against current evidence.
40. Qualified jurisdictional review is completed for the defined launch scope before relevant processing begins.

## 27. Required evidence pack

The operating privacy framework should retain:
- approved privacy policy and role matrix;
- processing activity inventory and data-flow diagrams;
- purpose and legal-basis assessments;
- privacy notices and version history;
- consent and preference records where applicable;
- rights request logs and fulfilment evidence;
- retention schedules and deletion verification;
- legal-hold and restriction decisions;
- processor and subprocessor due diligence and contracts;
- international transfer assessments and safeguards;
- AI provider and model data-processing assessments;
- DPIA screening and completed assessments where required;
- security test and tenant-isolation evidence;
- privacy incident records and notification decisions;
- training, review and independent assessment records.

Evidence must be lawfully obtained, access-controlled, current and limited to the claim it supports.

## 28. Open decisions and dependencies

The following require formal resolution:
- launch jurisdictions and applicable privacy regimes;
- legal entity roles and controller/processor allocation;
- initial processing inventory and data-flow completeness;
- privacy notice content and publication channels;
- legal bases for each purpose;
- DPO or equivalent appointment requirements;
- rights request deadlines and escalation contacts by jurisdiction;
- retention periods and statutory/contractual triggers;
- consent and preference service design;
- AI provider contracts, training use and retention terms;
- data hosting locations, transfer mechanisms and subprocessors;
- DPIA triggers and approval authority;
- backup deletion replay design and verification;
- evidence repository, access and retention controls.

Record each decision with owner, date, rationale, affected services, assumptions and review trigger.

## 29. Explicit limitations and assurance statement

This document defines a proposed privacy and data-protection architecture. It does not establish which privacy law applies to a particular AXIS activity, determine legal bases, complete a DPIA, appoint a DPO, prove that consent is valid, certify security, or demonstrate that individual rights workflows are implemented.

Privacy requirements depend on the legal entity, jurisdiction, actual processing, data subjects, purposes, roles, recipients and effective law. Qualified jurisdictional advice is required for material legal interpretations. Consent is not a universal legal basis, and rights may be subject to lawful conditions and exceptions.

No statement is made that AXIS currently collects, stores, transfers or deletes any particular category of personal data. No infrastructure region, processor, retention period, response deadline or privacy certification is asserted as operational fact.

Third-party data, software, models, standards and content must have documented permissions and licence terms supporting intended use. Public availability is not permission. Where rights are unclear, exclude the material pending written permission or a suitable licence.

## 30. Document control

| Field | Value |
|---|---|
| Document ID | AXIS-DPRA-001 |
| Version | 1.0 |
| Status | Proposed Privacy & Engineering Baseline — Subject to Review and Validation |
| Owner | Axis Ledger Lab Ltd |
| Review trigger | New jurisdiction, data category, purpose, AI provider, transfer, supplier, incident or material product change |
| Related document | AXIS-COR-001 — Compliance Obligations Register & Regulatory Change Architecture |
| Related document | AXIS-ERM-001 — Enterprise Risk Management Architecture |
| Related document | AXIS-DG-001 — Data Governance Architecture |
| Related document | AXIS-ZT-001 — Cybersecurity & Zero Trust Architecture |
| Related document | AXIS-BCDR-001 — Business Continuity, Disaster Recovery & Operational Resilience Architecture |
| Related document | AXIS-CSIM-001 — Customer Support, Service Desk & Incident Management Architecture |
| Related document | AXIS-AIG-001 — AI Governance Architecture |

**End of document.**
