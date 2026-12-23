# AXIS Global Mobility Trust Registry & Verified Participants Architecture

**Document ID:** AXIS-TR-001  
**Version:** 1.0  
**Status:** Proposed Engineering Architecture — Subject to Technical, Legal, Security and Domain Review  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** docs/governance/AXIS-TR-001-v1.0.md  
**Last updated:** 23 December 2026

> **Status and evidence notice:** This document defines a proposed architecture. It does not demonstrate that a trust registry has been implemented, that any organisation or individual has been assessed, that any credential is valid, or that AXIS has been recognised by a regulator, accreditation body, standards organisation or industry authority. “AXIS-verified” must never be presented as government approval, statutory authorisation, professional accreditation or universal industry recognition unless a competent authority has expressly granted that status and the claim is accurately scoped.

## 1. Executive summary

The AXIS Global Mobility Trust Registry is a proposed registry and policy service for representing participating organisations, people acting in professional roles, systems, devices, data sources, testing providers and AI agents that interact with AXIS mobility workflows.

The registry provides structured identity references, declared roles, evidence records, scoped assessments, permissions, status history and trust-policy decisions. It is designed to support the seven AXIS mobility domains:

1. Road and electric mobility.
2. Aviation.
3. Maritime.
4. Railway.
5. Heavy equipment.
6. Public transport.
7. Micromobility.

The registry does not create legal authority. It records claims and evidence about participants and enables AXIS services to make bounded, explainable access and workflow decisions. A participant's identity, legal existence, competence, accreditation, licence, authorisation, insurance, performance history and trust status are distinct attributes and must not be collapsed into a single score or badge.

## 2. Objectives

- Establish stable AXIS participant identifiers.
- Represent organisations, people, systems, devices, data issuers and AI agents.
- Record declared roles and domain-specific scopes.
- Link credentials, licences, accreditations, insurance evidence and other documents where lawfully supplied.
- Validate issuer identity and credential status where a reliable verification method exists.
- Record assessment scope, evidence, reviewer, time, result and limitations.
- Support suspension, expiry, revocation, dispute and appeal workflows.
- Provide machine-readable trust decisions to APIs and workflows.
- Enforce least-privilege access and tenant isolation.
- Maintain auditable histories without exposing confidential or personal data unnecessarily.

## 3. Non-goals and limitations

The registry does not:
- Issue professional licences, statutory approvals or regulated accreditations.
- Replace government, regulator, professional-body or accreditation-body registers.
- Guarantee the quality, safety or legality of a participant's work.
- Establish that an organisation is financially sound or insured beyond the evidence and period recorded.
- Convert self-declarations into independently verified facts.
- Guarantee the truth of a claim because a document is signed, hashed or stored.
- Provide a universal reputation score or automatic blacklist.
- Make an AI agent a legally accountable professional or competent person.
- Authorise safety-critical work or release-to-service without the required competent human and legal process.

## 4. Trust model and terminology

AXIS must use precise status language.

| Term | Meaning within AXIS |
|---|---|
| Identified | A registry record exists and an identity-check process has reached its stated result |
| Self-declared | The participant supplied the claim; AXIS has not independently established it |
| Evidence received | Supporting material has been submitted but not necessarily validated |
| Source validated | The source or issuer has been checked using a documented method |
| Credential checked | A credential's specified attributes and status were checked with its issuer or authoritative source where available |
| Scope assessed | A defined capability or role was assessed against documented criteria |
| Human reviewed | An authorised reviewer examined a defined submission |
| Independently assessed | A suitably independent assessor completed a documented assessment with stated scope |
| Suspended | One or more registry permissions or claims are temporarily restricted |
| Revoked | A specified credential, status or permission is no longer accepted by AXIS |
| Expired | A time-bounded credential or assessment has passed its recorded validity end |
| Disputed | A participant or authorised party has challenged a claim or decision |
| Restricted | Access or activity is limited by a policy decision |
| Rejected | A submission or application was not accepted, with a recorded reason |

These terms apply to particular claims, credentials, scopes or permissions. They do not necessarily describe the participant as a whole. A registry record may contain a mixture of current, expired, disputed and unverified claims.

## 5. Participant taxonomy

### 5.1 Organisations

Examples include manufacturers, operators, fleet owners, maintainers, repair providers, component suppliers, testing laboratories, inspection providers, insurers, financiers, recyclers, data providers and integration partners.

### 5.2 Individuals

Examples include technicians, engineers, inspectors, assessors, administrators and authorised representatives. Personal records must be minimised and processed under an identified lawful basis and appropriate privacy controls.

### 5.3 Technical identities

Examples include API clients, devices, gateways, edge nodes, data pipelines, service accounts, software services and AI agents. A technical identity must not be represented as a natural person or professional credential holder.

### 5.4 Issuers and assessors

An issuer is an organisation or authority that asserts or issues a credential or record. An assessor evaluates a defined claim or capability. The issuer and assessor may be the same entity only where the assessment policy permits and conflicts are disclosed.

## 6. Canonical registry data model

| Entity | Required purpose |
|---|---|
| Participant | Canonical AXIS registry record |
| ParticipantType | Organisation, individual, technical identity or other approved type |
| Identifier | Identifier, namespace, issuer and validity |
| OrganisationRelationship | Parent, subsidiary, representative, contractor or other declared relationship |
| Role | Participant's declared or assessed role |
| DomainScope | Mobility domain, activity and limitations |
| Credential | Licence, certificate, accreditation, training or other credential claim |
| CredentialIssuer | Issuing body and issuer identity evidence |
| EvidenceRecord | Document or data artefact supporting a claim |
| Assessment | A scoped review against a defined assessment scheme |
| Reviewer | Person or organisation conducting a review |
| PermissionGrant | Specific access or action permission |
| TrustDecision | Policy outcome with reasons and input references |
| StatusEvent | Status transition and effective period |
| Dispute | Challenge, response, review and resolution |
| AuditEvent | Traceable record of material actions |
| AIIdentity | Agent identity, owner/operator, capabilities and policy envelope |

All entities must use stable internal identifiers, schema versions, timestamps and provenance. Optional values must remain explicitly unknown when not supplied.

## 7. Identity proofing and participant onboarding

### 7.1 Onboarding stages

1. Application submitted by an authorised applicant.
2. Participant type and requested domains selected.
3. Contact and organisational representation claims collected.
4. Identity evidence collected under an approved policy.
5. Issuer and source validation performed where possible.
6. Duplicate and conflicting record checks performed.
7. Risk-based review assigned.
8. Application accepted, conditionally accepted, rejected or held for further evidence.
9. Participant ID issued after required checks.
10. Scope, permissions and review dates recorded.

### 7.2 Organisation checks

Depending on jurisdiction and purpose, checks may include legal name, registration number, registered status, registered address, beneficial ownership where lawful and necessary, authorised representative and relevant licences. AXIS must record the source and date of each check. A company registry lookup alone does not prove competence, solvency, insurance or quality.

### 7.3 Individual checks

Checks must be proportionate to the role and legal basis. Avoid collecting identity documents or sensitive personal information unless necessary. Where professional credentials are relevant, verify directly with the issuer or authoritative source where a reliable method exists. Record the exact credential, holder, scope, issuer, status, check date and limitations.

### 7.4 Technical identity checks

Technical identities require an accountable owner/operator, authentication credentials, permitted scopes, rotation and expiry policy, environment classification and revocation mechanism. API keys or certificates establish a technical authentication relationship, not the competence or trustworthiness of the organisation behind the service.

## 8. Credential and evidence verification

### 8.1 Credential record

A credential record should include:
- Credential type and unique reference where available.
- Holder and issuing organisation.
- Domain and activity scope.
- Jurisdiction and applicable restrictions.
- Issue and expiry dates.
- Status and status source.
- Verification method and time.
- Evidence references and content digests.
- Reviewer and decision record where human review is required.
- Revocation, suspension, renewal or supersession history.

### 8.2 Verification methods

Methods may include:
- Direct issuer API or registry query.
- Secure issuer portal confirmation.
- Signed credential validation.
- Written confirmation from an authorised issuer contact.
- Document review with corroborating evidence.
- Independent assessment by an appropriately qualified assessor.

The registry must record which method was used. If issuer access is unavailable, the record must say “not independently checked” or equivalent. A document's visual appearance or cryptographic signature alone does not establish that the issuer had authority to issue it or that its content remains current.

### 8.3 Evidence integrity

For each evidence item, record:
- Source and submitter.
- Original filename and media type where relevant.
- Content digest and storage reference.
- Submission and creation timestamps where known.
- Signature validation result where applicable.
- Licence, permission or legal basis for use.
- Confidentiality classification and retention rule.
- Verification scope and limitations.

A content hash supports integrity checking against a known file. It does not prove the truth, authorship, authority or legal admissibility of the content.

## 9. Domain-specific participant scopes

The registry must use explicit domain and activity scopes rather than a generic “mobility approved” label.

| Domain | Illustrative roles and scope examples |
|---|---|
| Road and electric mobility | Vehicle manufacturer, fleet operator, repair provider, battery service provider, inspection provider |
| Aviation | Aircraft operator, approved maintenance organisation where applicable, component supplier, inspection or testing provider |
| Maritime | Vessel operator, ship repair provider, marine equipment supplier, survey or testing provider |
| Railway | Railway undertaking, infrastructure manager, maintenance provider, rolling-stock supplier |
| Heavy equipment | Equipment manufacturer, plant operator, field service provider, attachment supplier |
| Public transport | Transit operator, fleet maintainer, depot service provider, accessibility equipment provider |
| Micromobility | Device manufacturer, shared fleet operator, repair provider, battery service provider |

These examples do not assert that AXIS has determined the legal scope or approval requirements in any jurisdiction. Domain experts and legal advisers must validate the role taxonomy before launch.

## 10. Trust assessment framework

### 10.1 Multi-dimensional assessment

Assessments should be dimension-specific, with evidence and limitations. Possible dimensions include:
- Identity confidence.
- Legal-entity status check.
- Credential validity.
- Domain competence evidence.
- Quality-management evidence.
- Insurance evidence and coverage period.
- Data integrity and security posture.
- Service history and performance evidence.
- Incident and corrective-action history.
- Governance and accountability.
- Data rights and privacy practices.

Do not aggregate these dimensions into a single universal score by default. If a use case requires a composite indicator, publish its methodology, weighting, evidence age, coverage gaps, uncertainty, conflicts and intended use. Prevent the score from being interpreted as legal approval or safety certification.

### 10.2 Decision outcomes

Proposed machine-readable outcomes:
- ALLOW — requested action is permitted by the current policy.
- ALLOW_WITH_CONDITIONS — action is permitted subject to explicit controls.
- REQUIRE_HUMAN_REVIEW — automated decision is insufficient.
- DENY — action is not permitted.
- SUSPEND — previously granted permission is temporarily blocked.
- EXPIRED — required credential or assessment is out of date.
- INDETERMINATE — evidence is missing, stale, conflicting or unavailable.

A decision is specific to a subject, action, resource, purpose, tenant, domain scope and time. ALLOW does not mean that the participant is universally trusted or approved.

### 10.3 Decision explainability

Every trust decision must record:
- Decision ID and policy version.
- Subject and requesting service.
- Requested action, resource and purpose.
- Domain and scope.
- Evidence and credential references considered.
- Status and freshness of each relevant claim.
- Decision outcome and machine-readable reason codes.
- Conditions, limitations and expiry.
- Human reviewer or approver where required.
- Correlation and audit references.

## 11. Trust lifecycle and status management

### 11.1 Lifecycle

Applied → Identity Review → Evidence Review → Scope Assessment → Active / Conditional / Rejected → Periodic Review → Renewed / Restricted / Suspended / Expired / Revoked.

A participant may have multiple independent scopes and credentials with different statuses.

### 11.2 Suspension

Suspension may be triggered by credible evidence of compromise, expired mandatory credential, unresolved serious discrepancy, issuer notification, security incident or policy breach. The suspension must identify affected permissions and scope. It must not automatically imply misconduct or wrongdoing.

### 11.3 Revocation and expiry

Revocation must identify the exact credential, claim, assessment or permission affected, the source of the revocation, effective time and reason category. Expiry is a time-based status and must not be confused with revocation. AXIS must not claim to revoke a credential issued by an external authority; it may record the issuer's revocation or withdraw its own acceptance of that credential.

### 11.4 Appeal and correction

Participants must have a documented route to challenge inaccurate data or decisions. The workflow should record the disputed field, basis, evidence, reviewer, response deadline where applicable and outcome. Corrected records must preserve traceability without unnecessarily exposing personal data.

## 12. Permissions and policy enforcement

Use role-based and attribute-based access control. Evaluate:
- Authenticated identity.
- Participant and tenant status.
- Requested resource and action.
- Domain and scope.
- Purpose and lawful basis.
- Credential and permission validity.
- Data classification.
- Geographic or contractual constraints.
- Required human approval.

Permissions should be granular, time-bounded and revocable. Access must be denied by default when required policy data is missing or cannot be evaluated safely. Do not infer access rights solely from participant category or a trust label.

## 13. AI agents and automated service identities

AI agents may be registered as technical participants with:
- Unique agent ID and accountable owner/operator.
- Model/provider and deployment version where relevant.
- Declared capabilities and permitted tools.
- Tenant, data and action scopes.
- Spending or transaction limits where applicable.
- Human approval requirements.
- Evaluation and monitoring references.
- Credential expiry, key rotation and revocation.
- Audit trail for tool calls and consequential actions.

An agent registry entry is not a professional licence or proof that the agent is safe. Agents must not impersonate human inspectors, engineers, assessors or regulators. Safety-critical and legally reserved decisions remain with authorised people and competent authorities.

## 14. APIs and integration contracts

Proposed API resources:
- `/v1/participants`
- `/v1/participants/{participantId}`
- `/v1/participants/{participantId}/identifiers`
- `/v1/participants/{participantId}/roles`
- `/v1/participants/{participantId}/scopes`
- `/v1/participants/{participantId}/credentials`
- `/v1/participants/{participantId}/evidence`
- `/v1/participants/{participantId}/assessments`
- `/v1/participants/{participantId}/status-events`
- `/v1/trust-decisions`
- `/v1/disputes`
- `/v1/issuers/{issuerId}`

Contract requirements:
- Versioned OpenAPI and JSON Schema definitions.
- Stable opaque IDs and pagination.
- Idempotency for submissions and status events.
- Object-level and tenant-level authorisation.
- Explicit error and reason codes.
- Rate limits, request signing where appropriate and correlation IDs.
- Webhook authentication, replay protection and retry policy.
- Credential and token expiry, rotation and revocation.
- Compatibility and deprecation policy.

External registry integrations require documented agreements, lawful access, technical validation and permitted-use review. Do not scrape or reuse protected data where the relevant terms or permissions do not allow it.

## 15. Security architecture

Minimum proposed controls:
- Strong authentication and MFA for privileged users.
- Tenant isolation and object-level authorisation.
- Least-privilege service identities and short-lived tokens where feasible.
- Encryption in transit and at rest.
- Managed secrets and cryptographic key lifecycle.
- Signed and auditable administrative actions.
- Rate limiting, bot and enumeration protection.
- Secure document upload, malware scanning and content validation.
- Immutable-in-intent audit trail with controlled correction.
- Monitoring for unusual credential checks, bulk exports and privilege escalation.
- Secure software supply-chain controls and vulnerability management.
- Incident response, backup and tested recovery.

Threat scenarios include forged credentials, compromised issuer accounts, impersonation, duplicate identities, insider manipulation, stale registry data, malicious uploads, API abuse, cross-tenant disclosure, compromised signing keys and AI prompt injection. Controls must be tested rather than assumed effective.

## 16. Privacy, confidentiality and data rights

- Define controller/processor roles and lawful basis per deployment and purpose.
- Collect only necessary identity and credential attributes.
- Restrict sensitive personal, beneficial ownership and security information.
- Separate public profile fields from restricted evidence.
- Apply retention and deletion schedules by data category and jurisdiction.
- Support access, correction, restriction and deletion workflows where legally required.
- Maintain legal holds only with a documented basis and authorised process.
- Record data sharing, exports and privileged access.
- Ensure that external evidence and datasets are used under documented permissions, including commercial-use rights where relevant.
- Do not expose personal data or confidential credential files through public participant search.

## 17. Registry transparency and public profile

A public profile, if enabled, should expose only approved fields, such as participant display name, declared service categories, limited domain scopes and a clear date-stamped status summary. It must not expose private credentials, identity documents, personal contact information, confidential assessments or sensitive operational details.

Any public badge must:
- State the exact claim and scope.
- Link to a public methodology.
- Display issue/check date and expiry where relevant.
- Explain what was not checked.
- Avoid terms such as “government approved”, “certified”, “safe” or “fully verified” unless that exact claim is substantiated and authorised.
- Provide a route to report inaccurate information.

## 18. Audit, monitoring and reporting

Record material actions including application, evidence submission, issuer checks, reviewer decisions, permission grants, trust decisions, status changes, exports, disputes and administrative overrides.

Audit records should include actor/service identity, action, target, timestamp, policy version, outcome, reason code and correlation ID. Protect audit data against unauthorised alteration and restrict access. Monitoring should identify stale credentials, unusual access patterns, failed verification attempts, anomalous status changes and repeated disputes without treating an alert as proof of misconduct.

## 19. Testing and acceptance criteria

These are proposed requirements; none is considered passed until implemented and supported by test evidence.

- **TR-AC-001:** Participant IDs are stable and unique within the AXIS namespace.
- **TR-AC-002:** Participant type distinguishes organisations, individuals and technical identities.
- **TR-AC-003:** Roles and scopes are domain-specific and time-bounded where applicable.
- **TR-AC-004:** Self-declared claims cannot be displayed as independently verified.
- **TR-AC-005:** Credential checks record method, issuer, date, scope and limitations.
- **TR-AC-006:** Expired and revoked credentials are distinguishable.
- **TR-AC-007:** AXIS does not claim to revoke credentials issued by external authorities.
- **TR-AC-008:** Trust decisions are specific to action, resource, purpose and scope.
- **TR-AC-009:** Missing or conflicting required evidence produces an indeterminate or human-review outcome.
- **TR-AC-010:** No universal trust score is generated without an approved transparent methodology.
- **TR-AC-011:** Suspensions affect only the documented scope and permissions.
- **TR-AC-012:** Disputes and corrections preserve traceability.
- **TR-AC-013:** Tenant isolation prevents unauthorised cross-tenant access.
- **TR-AC-014:** Object-level access tests cover all registry resources.
- **TR-AC-015:** Public profile responses exclude restricted evidence and personal data.
- **TR-AC-016:** Technical identities have accountable owners, scopes and revocation.
- **TR-AC-017:** AI agents cannot acquire human professional roles by registration.
- **TR-AC-018:** Audit events are generated for privileged changes and administrative overrides.
- **TR-AC-019:** API retries do not create duplicate credential or status records.
- **TR-AC-020:** External issuer outages do not silently convert unknown status to valid.
- **TR-AC-021:** Data retention, correction and deletion workflows follow approved policies.
- **TR-AC-022:** Credential upload controls reject prohibited or malicious content.
- **TR-AC-023:** Accessibility and usability tests cover onboarding and dispute workflows.
- **TR-AC-024:** Public language does not imply statutory approval, certification or universal recognition without authority.

## 20. Threat model

| Threat | Impact | Proposed control |
|---|---|---|
| Forged credential | False capability or access claim | Issuer verification, provenance and scoped review |
| Compromised issuer | False or manipulated status | Issuer authentication, monitoring and emergency trust-root revocation |
| Stale credential | Invalid access or unsafe assumption | Expiry, refresh schedule and indeterminate fallback |
| Impersonation | Fraudulent participant actions | Identity proofing, MFA and credential binding |
| Insider manipulation | Unauthorised trust changes | Separation of duties, signed audit and independent review |
| Score misuse | Unfair or misleading participant ranking | Avoid universal score; publish methodology and limitations |
| Data leakage | Privacy or commercial harm | Data minimisation, field-level access and export monitoring |
| Cross-tenant access | Confidential data exposure | Tenant isolation and automated negative tests |
| Agent privilege escalation | Unauthorised automated actions | Narrow scopes, policy enforcement and human approval |
| External API compromise | Incorrect trust decisions | Contract validation, source freshness and fail-closed policy |

## 21. Operational governance

- Registry product owner: approves product scope and user-facing claims.
- Identity operations: administers onboarding and identity checks under approved procedures.
- Credential verification team: records issuer checks and evidence scope.
- Domain reviewers: assess domain-specific roles and criteria within competence.
- Security owner: governs security controls, incident response and privileged access.
- Privacy/data governance owner: approves data handling, sharing and retention.
- Independent assessor: performs separately commissioned assessments where required.
- Appeals reviewer: reviews disputed decisions with appropriate independence.

No single administrator should be able to create a participant, approve its high-risk credentials and grant unrestricted permissions without separation-of-duties controls and audit.

## 22. Delivery roadmap

**Phase 0 — Policy and domain discovery**
- Define participant taxonomy and initial domain.
- Identify authoritative issuers and lawful verification routes.
- Define evidence, privacy, retention and appeal policies.
- Approve assessment methodology and user-facing terminology.

**Phase 1 — Registry foundation**
- Implement participant, identifier, role and scope records.
- Implement authentication, tenant isolation and audit events.
- Implement application and evidence-submission workflows.
- Use synthetic or properly licensed test data.

**Phase 2 — Credential and assessment workflows**
- Implement issuer checks, expiry and revocation status.
- Implement reviewer queues, separation of duties and dispute handling.
- Add explainable trust decisions and policy evaluation.

**Phase 3 — Controlled integrations**
- Integrate selected external issuers only with documented permission.
- Add signed webhooks and integration monitoring.
- Test failure, stale-data and issuer-outage scenarios.

**Phase 4 — Domain pilots**
- Pilot with a limited set of participants in a selected domain.
- Validate assessment criteria with domain specialists.
- Commission scoped security and privacy assessments.
- Measure false acceptance, false rejection and review workload.

**Phase 5 — Multi-domain operation**
- Add domain scopes only after specialist review.
- Establish operational support, incident response and governance.
- Complete independent assurance and production-readiness gates.
- Publish transparent methodology and limitations.

## 23. Dependencies and related AXIS specifications

This architecture should align with:
- AXIS Universal Mobility Identity and Trust Architecture.
- AXIS Digital Passport & Lifecycle Identity Architecture (AXIS-DP-001).
- AXIS Regulatory Intelligence & Compliance Architecture (AXIS-REG-001).
- AXIS Data Governance and Data Security architectures.
- AXIS API Platform and API Security architecture.
- AXIS Zero Trust and Supply Chain Security architecture.
- AXIS AI Governance, Model Registry and AI Evaluation.
- AXIS Agent Trust Registry and Multi-Agent Orchestration.
- AXIS Evidence, Verification and Safety Case specifications.
- AXIS Event Architecture and Workflow Orchestration.

This document does not override existing architecture decisions, domain regulations or contractual obligations. Conflicts require a recorded architecture decision and appropriate specialist review.

## 24. Open decisions

1. Which participant types and domain are in the initial pilot?
2. Which issuers can be queried directly and under what agreements?
3. What identity-proofing assurance levels are proportionate to each action?
4. Which credential types require independent verification?
5. Who may approve high-risk scopes and who hears appeals?
6. What evidence retention periods apply by jurisdiction and credential class?
7. Which public profile fields, if any, are appropriate?
8. What constitutes a material security or integrity incident requiring suspension?
9. How are conflicts of interest declared and managed?
10. What independent assessment arrangements and service levels are required?

## 25. Definition of done

This specification is complete as a proposed architecture when participant types, identity and credential models, status semantics, trust decisions, privacy and security boundaries, APIs, workflows, tests, governance and open decisions are documented. Implementation requires approved engineering work, integration agreements, lawful data access, testing and operational procedures. Production release requires separate legal, security, privacy, domain and operational sign-off.

## 26. Final status

**AXIS-TR-001 v1.0 — Proposed Engineering Architecture.**

The proposed registry is a scoped trust and evidence coordination service for global mobility participants and technical identities. It distinguishes identity from competence, credentials from permissions, source validation from factual truth, and AXIS workflow acceptance from statutory approval. No participant should be described as verified beyond the precise claim, scope, evidence, method and date recorded. All external data, software, standards and content must have documented rights for the intended use.
