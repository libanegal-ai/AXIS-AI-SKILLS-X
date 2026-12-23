# AXIS Global Mobility Evidence & Verification Infrastructure Architecture

**Document ID:** AXIS-EV-001  
**Version:** 1.0  
**Status:** Proposed Engineering Architecture — Subject to Technical, Legal, Security and Domain Validation  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** docs/governance/AXIS-EV-001-v1.0.md  
**Last updated:** 23 December 2026

> **Evidence and assurance notice:** This document defines a proposed architecture, not an implemented or independently assessed system. It does not establish that any asset, component, participant, test result or record is verified. AXIS verification labels describe only the precise checks performed by AXIS or an identified third party. They are not substitutes for statutory approvals, accredited testing, certification, legal determinations, professional judgement or decisions reserved to competent authorities.

## 1. Executive summary

The AXIS Global Mobility Evidence & Verification Infrastructure is a proposed common service for collecting, structuring, validating, reviewing, linking and auditing evidence used across the AXIS mobility platform. It connects evidence to assets, components, participants, lifecycle events, tests, inspections, maintenance records, regulatory controls and digital passports.

The infrastructure supports seven mobility domains:

1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

The core design principle is to distinguish **a submitted record**, **a technically validated record**, **a source-authenticated record**, **a reviewed claim**, **an independently assessed result**, and **a formal decision issued by an authorised body**. These states are not interchangeable.

The service provides a reusable evidence lifecycle, provenance model, verification workflows, integrity controls, policy enforcement, audit trail, APIs and acceptance criteria. It is intended to underpin the AXIS Digital Passport, Trust Registry, Regulatory Intelligence, Testing Network, Safety Case and Data Exchange capabilities.

## 2. Goals

- Establish a canonical evidence record and evidence reference.
- Preserve source, issuer, submitter, method, timestamps, scope and limitations.
- Associate evidence with assets, components, participants, claims, events and controls.
- Validate file integrity, structure, signatures and metadata where supported.
- Provide configurable human-review and independent-assessment workflows.
- Track evidence status, expiry, supersession, dispute and revocation.
- Maintain traceable links between evidence and decisions.
- Apply privacy, data-rights, retention and access policies.
- Support domain-specific evidence requirements without assuming one universal rule set.
- Expose auditable APIs and exportable evidence packages.

## 3. Non-goals

This infrastructure does not:
- Make a submitted document true merely because it is stored.
- Guarantee that an issuer is competent or legally authorised.
- Convert a hash or digital signature into proof of factual accuracy.
- Replace accredited testing laboratories, statutory inspections or regulators.
- Issue certificates, licences, approvals or legal opinions unless AXIS is separately authorised to do so.
- Replace manufacturer safety controls, BMS protection, safety cases or qualified engineering judgement.
- Decide that an asset is safe, airworthy, seaworthy, roadworthy or fit for service.
- Automatically approve safety-critical work based solely on AI output.
- Grant commercial rights to third-party data or documents.
- Guarantee that an external party accepts an AXIS evidence package.

## 4. Core principles

1. **Evidence is claim-specific:** every item supports one or more explicit claims within a defined scope.
2. **Provenance is mandatory:** record where evidence came from and who supplied it.
3. **Verification is bounded:** state exactly what was checked, by whom, when and using which method.
4. **No status inflation:** schema validation, signature validation and source authentication do not prove the underlying claim.
5. **Preserve originals:** maintain an appropriately protected original artefact or a documented reference to it.
6. **Corrections are traceable:** never silently overwrite material evidence or decisions.
7. **Independent means independent:** disclose conflicts of interest and the relationship between submitter, issuer and reviewer.
8. **Human accountability:** decisions reserved to qualified people or competent authorities remain with them.
9. **Privacy and data rights:** process only data with a valid basis and permissions covering the intended use.
10. **Domain specificity:** evidence requirements depend on asset type, jurisdiction, application and claim.
11. **Security by design:** evidence may contain malware, sensitive personal data, trade secrets or operational security information.
12. **Uncertainty is visible:** missing, stale, contradictory or inconclusive evidence must remain explicit.

## 5. Evidence domain model

### 5.1 Core entities

| Entity | Description |
|---|---|
| EvidenceRecord | Canonical record describing an evidence artefact or source |
| EvidenceObject | Stored file, dataset, signed statement, test result or external reference |
| Claim | A specific proposition the evidence is intended to support |
| EvidenceRelationship | Link between evidence and claim, asset, component, participant, event or control |
| Source | Originating system, organisation, person or device |
| Issuer | Party that formally issued a document or result |
| Submitter | Party that delivered the evidence to AXIS |
| VerificationRun | A recorded technical or procedural check |
| Review | Human review of evidence and its scope |
| Assessment | Independent or specialist assessment against documented criteria |
| Decision | A bounded outcome made by an authorised actor or external authority |
| Dispute | Challenge to authenticity, accuracy, relevance or interpretation |
| EvidencePackage | A controlled bundle assembled for a defined recipient and purpose |
| RetentionPolicy | Rule governing storage, retention, deletion and legal hold |
| AuditEvent | Record of access, change, review, export or decision |

### 5.2 Evidence-to-claim relationship

Evidence must not exist only as an unqualified attachment. Each material evidence item should be linked to:
- The claim or claims it supports.
- The subject asset, component or participant.
- The relevant lifecycle event or time period.
- The applicable domain and configuration.
- The source and issuer.
- The verification and review status.
- Any limitations, exceptions or conflicting evidence.

One evidence item may support multiple claims, but each relationship must state its intended relevance. A test report for one battery configuration must not be silently reused to substantiate a materially different configuration.

## 6. Evidence classification

AXIS should distinguish evidence by origin and nature:

- **FIRST_PARTY:** generated or supplied by the participant whose activity or asset is being described.
- **SECOND_PARTY:** supplied by a counterparty with a direct commercial or operational relationship.
- **THIRD_PARTY:** supplied by an external party.
- **INDEPENDENT_ASSESSMENT:** produced by an assessor whose independence and scope have been documented.
- **AUTHORITATIVE_SOURCE:** obtained from a competent authority or source whose authority for the specific data field has been established.
- **MACHINE_OBSERVATION:** generated by a device or system, with device identity and calibration or configuration context where relevant.
- **AI_DERIVED:** generated or transformed by an AI model; must retain input references and model provenance.
- **SELF_DECLARATION:** assertion by a participant without independent corroboration.

Classification does not itself determine reliability. A first-party manufacturer record may be authoritative for a particular manufacturing fact, while an official register may be authoritative for a registration status. Authority must be assessed field by field and jurisdiction by jurisdiction.

## 7. Evidence status model

Proposed status values:

| Status | Meaning | Does not establish |
|---|---|---|
| RECEIVED | Evidence submitted to AXIS | Authenticity or truth |
| QUARANTINED | Isolated pending security or policy checks | Rejection or acceptance |
| STRUCTURE_VALIDATED | Format and schema checks passed | Source authority or factual accuracy |
| INTEGRITY_CHECKED | Stored content matches recorded digest | Authorship or truth |
| SIGNATURE_VALIDATED | Signature checks passed against a configured trust policy | Signer's legal authority or claim accuracy |
| SOURCE_AUTHENTICATED | Source identity checked using a documented method | Competence or factual correctness |
| HUMAN_REVIEWED | A reviewer examined a defined scope | Independent assurance |
| INDEPENDENTLY_ASSESSED | A suitably independent assessor completed a scoped assessment | Universal approval or certification |
| ACCEPTED_FOR_PURPOSE | Evidence accepted for a named AXIS workflow and purpose | Acceptance by external authorities |
| DISPUTED | Authenticity, relevance or interpretation challenged | That the challenge is proven |
| REJECTED | Not accepted for the specified purpose | That every underlying fact is false |
| EXPIRED | Validity period or review date passed | That historical evidence never existed |
| SUPERSEDED | Replaced by a newer record or revision | That the prior record should be erased |
| REVOKED | Acceptance or validity withdrawn by the relevant issuer or AXIS within its own authority | External credential revocation unless issuer confirms it |

Status is scoped to an evidence item, claim, workflow and time. An evidence item may be accepted for one informational purpose and unsuitable for a safety-critical or regulatory purpose.

## 8. Evidence ingestion architecture

### 8.1 Ingestion channels

- Authenticated user portal.
- Mobile technician or inspector application.
- Partner API.
- Approved external registry integration.
- Device or edge gateway.
- Laboratory or testing provider integration.
- Controlled bulk import.

### 8.2 Ingestion pipeline

1. Authenticate submitter and identify tenant.
2. Check permission, purpose and data rights.
3. Validate request size, file type and declared content type.
4. Quarantine uploaded content.
5. Run malware and content safety checks using approved tools.
6. Calculate cryptographic digest and assign evidence ID.
7. Capture source, submitter, issuer, timestamps and provenance.
8. Validate schema and required metadata.
9. Detect duplicates and potential conflicts.
10. Route to automated checks, human review or specialist assessment.
11. Record status and decision with policy version.
12. Notify authorised parties and emit an audit event.

Failures must produce explicit reason codes. An ingestion failure must not leave an evidence item appearing accepted.

### 8.3 Source timestamps

Keep separate fields for:
- Source creation time.
- Event or observation time.
- Issuer publication time.
- Submitter upload time.
- AXIS ingestion time.
- Verification time.
- Review or decision time.

Preserve original timezone and normalise machine comparisons to UTC. Do not fabricate missing timestamps.

## 9. Provenance and chain of custody

For each evidence item, record where available:
- Evidence ID and revision.
- Original filename, format and media type.
- Content digest and algorithm.
- Source and submitter identities.
- Issuer identity and authority basis.
- Creation, observation, issue and ingestion times.
- Collection method and relevant device identity.
- Instrument, calibration and configuration information where applicable.
- Transfer events and custody changes.
- Storage location reference and access classification.
- Signature and certificate validation results.
- Licence, permission or lawful basis for processing.
- Review history, comments and limitations.
- Supersession, dispute and revocation links.

A chain-of-custody record documents recorded transfers and handling; it does not independently prove that every handling step was truthful or that the original observation was correct.

## 10. Cryptographic integrity and digital signatures

Proposed controls:
- Cryptographic digests for uploaded objects.
- Digital signatures for supported issuer submissions.
- Managed key storage and rotation.
- Trust-store governance and issuer onboarding.
- Certificate validity and revocation checking where applicable.
- Timestamp validation where a trusted timestamp source is available.
- Key compromise and emergency revocation procedures.
- Periodic integrity re-checks for retained objects.

A valid signature means the submitted bytes were signed by a key that passed the configured validation process. It does not automatically establish the signer's legal authority, competence, intent, or the truth of the signed statement. Key ownership and issuer authority must be separately established.

Do not place confidential evidence or personal data directly on a public blockchain. Any future external-ledger use requires separate privacy, security, legal, cost and governance review.

## 11. Verification workflow

### 11.1 Technical validation

Checks may include:
- Schema and required-field validation.
- File integrity and digest validation.
- Signature validation.
- Timestamp plausibility.
- Duplicate detection.
- Metadata completeness.
- Source endpoint authentication.
- Device identity and calibration metadata checks.

Technical validation must produce granular results. A passed file-format check must not be represented as verification of the underlying claim.

### 11.2 Source and issuer validation

Where feasible:
- Identify the issuer and its relevant authority.
- Check the issuer through a reliable source.
- Query an authorised issuer endpoint or register.
- Record the exact fields and status checked.
- Capture check time and source response reference.
- Record limitations or unavailable verification routes.

If an authoritative check cannot be completed, state that explicitly. Do not substitute a search-engine result or an unverified copy for direct issuer confirmation where the use case requires authoritative verification.

### 11.3 Human review

Human review must identify:
- Reviewer and role.
- Competence or authority basis relevant to the review.
- Scope of review.
- Evidence examined.
- Criteria and policy version.
- Findings, exceptions and limitations.
- Decision and rationale.
- Review time and next review date.

A reviewer must not be described as independent if they have a material conflict of interest. Conflicts must be declared and handled under policy.

### 11.4 Independent assessment

Independent assessment requires:
- Defined scope and assessment criteria.
- Assessor identity and independence declaration.
- Relevant competence or accreditation evidence where required.
- Method and sampling approach.
- Findings, nonconformities and limitations.
- Report issue date and validity or review period.
- Clear statement of what was not assessed.

AXIS may record an independent assessment but must not claim the assessor's authority or accreditation exceeds the evidence provided.

## 12. Evidence packages and decision traceability

An evidence package is assembled for a defined purpose and recipient. It should contain:
- Package ID, issue time and expiry or review date where relevant.
- Subject asset, component, participant or claim.
- Requested purpose and recipient.
- Included evidence references and revisions.
- Evidence status and provenance summaries.
- Verification and review results.
- Known conflicts, missing items and limitations.
- Applicable policy and schema versions.
- Export integrity manifest and audit reference.

The package must distinguish source documents from AXIS summaries and AI-generated commentary. A package is not a certificate unless issued under a separately authorised certification scheme.

## 13. Integration with AXIS platform capabilities

### 13.1 Digital Passport

Attach evidence references to passport claims, component records and lifecycle events. Passport views must display evidence status and scope without implying every field is verified.

### 13.2 Trust Registry

Use participant and issuer identity references to assess source authenticity, credential status and permission. A trust-registry status does not prove the truth of every evidence item supplied by that participant.

### 13.3 Testing and Inspection

Capture test request, sample identity, configuration, method, conditions, instruments, calibration metadata, provider, results, uncertainty and report. The testing provider remains responsible for its report and professional obligations.

### 13.4 Regulatory Intelligence

Map evidence to a specific regulatory control, jurisdiction, applicability profile and effective date. An evidence link does not itself prove legal compliance. Regulatory interpretation and formal determinations remain with competent parties.

### 13.5 Safety Case and Risk Intelligence

Link hazards, claims, controls, verification evidence and residual risk assessments. AI-generated risk analysis must be labelled and cannot replace a competent safety authority or approved safety process.

### 13.6 Data Exchange

Share only the minimum permitted evidence metadata or artefacts under the applicable permission and agreement. Record recipient, purpose, scope, export and revocation status.

## 14. Domain-specific evidence profiles

| Domain | Illustrative evidence categories |
|---|---|
| Road and electric mobility | Manufacturer specifications, vehicle configuration, service records, inspection results, battery test reports, recall and repair evidence |
| Aviation | Maintenance records, component traceability, inspection findings, approved organisation records and relevant authority references |
| Maritime | Survey and inspection reports, maintenance, equipment test results, vessel configuration and registry references |
| Railway | Rolling-stock configuration, maintenance records, inspection, component and infrastructure interface evidence |
| Heavy equipment | Machine inspection, service history, operating-hour records, attachment compatibility and component tests |
| Public transport | Fleet maintenance, accessibility equipment inspections, safety-related service evidence and operator records |
| Micromobility | Device identity, battery and controller component records, repair, inspection and fleet maintenance evidence |

These categories are illustrative. Domain specialists must define mandatory evidence, methods, retention and authority requirements for each jurisdiction and use case.

## 15. Battery evidence profile

Battery-related evidence may include:
- Pack, module and cell identity where available.
- Manufacturer and configuration data.
- BMS-originated telemetry references.
- Test conditions and environmental context.
- Test equipment identity and calibration status.
- Capacity, resistance, thermal and diagnostic measurements.
- State-of-health estimates and uncertainty.
- Fault and event history.
- Repair, replacement and warranty records.
- Transport, storage, reuse and recycling records.

Every measurement or estimate must include its source, method, units, conditions, time and limitations. AXIS must not apply generic safety thresholds across different chemistries and applications. Battery evidence does not override BMS protections, manufacturer limits, accredited testing or qualified engineering decisions.

## 16. AI-assisted evidence processing

AI may assist with:
- Document classification and metadata extraction.
- Duplicate and inconsistency detection.
- Entity matching suggestions.
- Evidence-to-claim mapping suggestions.
- Completeness checks.
- Summarisation and translation.
- Anomaly triage and review prioritisation.

AI must not:
- Invent missing values, issuer identities, signatures or test results.
- Promote evidence to independently verified status.
- certify a participant, asset or component.
- resolve a material dispute without an authorised process.
- issue statutory or professional decisions.
- conceal uncertainty, contradictory sources or extraction errors.

Each AI output must retain model and version, timestamp, input references, extraction confidence where available, validation state and human review state. Human reviewers must be able to inspect source material and correct extraction errors.

## 17. Privacy, confidentiality and data rights

Evidence may include personal data, commercially sensitive information, security-sensitive operational data and protected intellectual property. Controls include:
- Purpose limitation and data minimisation.
- Documented lawful basis and contractual permissions.
- Field- and object-level access control.
- Encryption and secure key management.
- Redaction and selective disclosure.
- Data residency and cross-border transfer review.
- Retention schedules, legal holds and deletion workflows.
- Access, correction and restriction processes where required.
- Audit of views, exports and privileged actions.

Do not ingest or redistribute standards text, proprietary reports, datasets, software or third-party content unless documented rights permit the intended use, including commercial use where relevant. Record attribution and share-alike conditions. Public availability alone is not permission.

## 18. Security and abuse cases

Threats include:
- Malicious uploads and malware.
- Forged or altered evidence.
- Compromised issuer keys.
- False source attribution.
- Replayed or duplicated submissions.
- Insider manipulation of review status.
- Evidence substitution after approval.
- Cross-tenant disclosure.
- Bulk scraping or unauthorised exports.
- AI prompt injection through uploaded documents.
- Poisoned training or retrieval data.
- Denial of service against issuer verification endpoints.

Controls should include quarantine, malware scanning, content hashing, signed submissions where appropriate, separation of duties, immutable-in-intent audit, strict access control, rate limiting, secure AI ingestion, source allowlists where justified, incident response and periodic security testing.

## 19. Data storage and retention

Proposed storage components:
- Relational store for evidence metadata, claims, relationships and status.
- Encrypted object storage for evidence artefacts.
- Event log for status transitions and custody events.
- Search index for authorised metadata discovery.
- Audit store with separate access controls and integrity monitoring.
- Key-management service for encryption and signing operations.

Retention is defined by evidence class, jurisdiction, contract, purpose and legal hold. The service must support lifecycle expiry, deletion, archival, legal hold and backup expiry. Deletion from primary storage must not be misrepresented as immediate removal from all backups or previously exported recipient copies.

## 20. API and event contracts

Proposed REST resources:
- `/v1/evidence`
- `/v1/evidence/{evidenceId}`
- `/v1/evidence/{evidenceId}/claims`
- `/v1/evidence/{evidenceId}/provenance`
- `/v1/evidence/{evidenceId}/verification-runs`
- `/v1/evidence/{evidenceId}/reviews`
- `/v1/evidence/{evidenceId}/disputes`
- `/v1/evidence-packages`
- `/v1/verification-requests`

Proposed event types:
- `evidence.received`
- `evidence.quarantined`
- `evidence.validated`
- `evidence.source_authenticated`
- `evidence.reviewed`
- `evidence.assessed`
- `evidence.disputed`
- `evidence.rejected`
- `evidence.expired`
- `evidence.superseded`
- `evidence.revoked`
- `evidence.exported`

All APIs require versioned schemas, authentication, tenant and object-level authorisation, idempotency, rate limiting, correlation IDs, audit events and documented error semantics. Event consumers must be idempotent and handle retries, out-of-order delivery and replay.

## 21. Testing and acceptance criteria

These are proposed acceptance criteria and are not passed until implementation and test evidence exist.

- **EV-AC-001:** Each evidence record receives a stable unique AXIS ID.
- **EV-AC-002:** Evidence is linked to at least one defined subject or claim, or explicitly marked as unlinked pending review.
- **EV-AC-003:** Source, submitter and issuer are represented separately.
- **EV-AC-004:** Source time, event time and ingestion time are distinct.
- **EV-AC-005:** Content digest is reproducible for retained original bytes.
- **EV-AC-006:** Schema validation does not imply factual verification.
- **EV-AC-007:** Signature validation does not imply issuer authority or claim truth.
- **EV-AC-008:** AI cannot elevate evidence to independently assessed or accepted status.
- **EV-AC-009:** Evidence status is scoped to claim and purpose.
- **EV-AC-010:** Conflicting evidence remains visible and traceable.
- **EV-AC-011:** Corrections and supersession preserve version history.
- **EV-AC-012:** Expiry and revocation are distinct states.
- **EV-AC-013:** Reviewer identity, scope, criteria and rationale are recorded.
- **EV-AC-014:** Independent assessments record assessor independence and limitations.
- **EV-AC-015:** Evidence exports include provenance, status and limitations.
- **EV-AC-016:** Tenant isolation and object-level access controls pass negative tests.
- **EV-AC-017:** Quarantine and upload scanning prevent untrusted content from entering trusted workflows.
- **EV-AC-018:** Duplicate and replay submissions are handled idempotently.
- **EV-AC-019:** Retention, legal hold and deletion workflows follow approved policy.
- **EV-AC-020:** Access and export events are auditable.
- **EV-AC-021:** AI extraction results retain model version and source references.
- **EV-AC-022:** Domain profiles prevent inappropriate cross-domain rule reuse.
- **EV-AC-023:** Battery outputs include measurement context and uncertainty where applicable.
- **EV-AC-024:** No user interface implies certification, statutory approval or universal recognition without documented authority.
- **EV-AC-025:** External data and content have documented rights for the intended use.
- **EV-AC-026:** Disaster recovery and evidence integrity re-checks are tested.

## 22. Operational metrics

Potential operational measures include:
- Evidence ingestion success and rejection rates.
- Median time from submission to initial validation.
- Human-review queue age and completion time.
- Percentage of evidence with complete provenance metadata.
- Expired evidence not refreshed within policy windows.
- Duplicate and conflicting evidence detection rates.
- Verification endpoint availability and freshness.
- Dispute volumes, resolution times and reversal rates.
- Export and access-policy violations.
- Integrity-check failures and security incidents.

Metrics must be interpreted with context. A high acceptance rate is not necessarily a sign of quality; it may indicate weak review criteria.

## 23. Delivery roadmap

**Phase 0 — Evidence policy and domain design**
- Define evidence taxonomy and claim model.
- Establish source and issuer validation procedures.
- Define evidence classes, retention and data rights.
- Agree reviewer independence and escalation rules.

**Phase 1 — Core evidence service**
- Implement evidence metadata, object storage and content digests.
- Implement secure ingestion, quarantine and schema validation.
- Implement provenance and audit events.
- Use synthetic or properly licensed test material.

**Phase 2 — Verification and review**
- Add signature and source validation where supported.
- Add human review, disputes and correction workflows.
- Add evidence-to-claim and evidence-to-passport links.
- Implement status and policy enforcement.

**Phase 3 — Controlled integrations**
- Integrate selected testing providers, issuers and partner systems under documented agreements.
- Add API/webhook contracts and monitoring.
- Validate source outages, stale records and conflicting evidence.

**Phase 4 — Domain pilots**
- Pilot selected evidence workflows in one mobility domain.
- Evaluate data quality, reviewer consistency, usability and false acceptance/rejection.
- Commission independent security, privacy and domain assessments.

**Phase 5 — Multi-domain operations**
- Expand profiles after domain expert review.
- Establish support, incident response and service objectives.
- Complete operational readiness and separate production approvals.

## 24. Governance and separation of duties

- Evidence submitters cannot approve their own high-risk evidence without a formally approved exception and compensating controls.
- Reviewers must disclose conflicts of interest.
- Administrators may manage workflow but cannot silently alter the substance of an independent assessment.
- Trust and verification policies must be version-controlled and approved.
- High-impact status changes require recorded authorisation.
- Independent assessment claims must be supported by documented assessor scope and independence.
- All overrides require reason, approver and audit record.

## 25. Dependencies and related AXIS specifications

This specification aligns with:
- AXIS Digital Passport & Lifecycle Identity Architecture (AXIS-DP-001).
- AXIS Global Mobility Trust Registry Architecture (AXIS-TR-001).
- AXIS Regulatory Intelligence & Compliance Architecture (AXIS-REG-001).
- AXIS Safety Case and Hazard Management Architecture.
- AXIS Risk Intelligence and Predictive Safety Architecture.
- AXIS Testing and Benchmarking capabilities.
- AXIS Data Governance and Data Security architectures.
- AXIS API Platform and API Security architecture.
- AXIS Zero Trust and Supply Chain Security architecture.
- AXIS AI Governance, Model Registry and AI Evaluation.
- AXIS Event Architecture and Workflow Orchestration.
- AXIS Global Mobility Data Exchange and Interoperability architecture.

Where requirements conflict, resolve them through the documented architecture decision process and relevant legal, privacy, security and domain review.

## 26. Open decisions

1. Which domain and evidence workflow will be implemented first?
2. Which evidence types require issuer confirmation?
3. Which independent assessors or testing providers may participate, and under what agreements?
4. What constitutes sufficient evidence for each claim and purpose?
5. What retention schedules apply to each evidence category?
6. Which signature and trust frameworks are appropriate in each jurisdiction?
7. How are conflicts of interest assessed and recorded?
8. What evidence may be shared in a public or portable passport?
9. What are the operational recovery and integrity-monitoring objectives?
10. Which decisions require external authority or qualified human approval?

## 27. Definition of done

This document is complete as a proposed architecture when the evidence model, ingestion pipeline, provenance, verification states, human and independent review, privacy, security, APIs, acceptance criteria, operations and governance are specified. Implementation requires approved engineering, documented data rights, working integrations and test evidence. Production use requires separate legal, privacy, security, domain and operational approval.

## 28. Final status

**AXIS-EV-001 v1.0 — Proposed Engineering Architecture.**

The proposed infrastructure provides a common evidence lifecycle and verification framework for AXIS Global Mobility. It preserves the distinction between submitted information, technical checks, source authentication, human review, independent assessment and formal decisions by competent authorities. No verification claim may exceed its documented scope, method, evidence, issuer authority and date. All external datasets, standards, documents, software and content must have documented rights for the intended use, including commercial use where relevant.
