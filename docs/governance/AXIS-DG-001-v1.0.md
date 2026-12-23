# AXIS Data Governance, Privacy and Information Security Policy

**Document ID:** AXIS-DG-001  
**Version:** 1.0  
**Status:** Proposed policy baseline — subject to legal, privacy, security and stakeholder review  
**Applies to:** AXIS Universal Global Mobility Intelligence Infrastructure and AXIS-AI-SKILLS-X  
**Policy owner:** To be formally assigned  
**Effective date:** Not effective until approved by the authorised policy owner  
**Last updated:** 23 December 2026

---

## 1. Purpose

This policy establishes the proposed governance rules for collecting, accessing, using, processing, sharing, storing, retaining, exporting and deleting information handled by AXIS.

Its objectives are to:

- Protect personal, confidential, commercially sensitive and security-relevant information.
- Establish accountable data ownership and stewardship.
- Ensure data use has a defined purpose and an appropriate legal and contractual basis.
- Prevent unauthorised cross-tenant access and disclosure.
- Govern AI processing, retrieval, inference, tool use and generated outputs.
- Ensure that data, datasets, software, models and other assets are used only where rights and permissions support the intended use.
- Define retention, deletion, incident handling and evidence requirements.
- Make governance controls testable and auditable.

This is a proposed policy baseline, not a legal opinion, privacy certification, security certification or evidence that technical controls have been implemented.

## 2. Scope

This policy applies to:

- AXIS services, applications, APIs, databases, infrastructure and integrations.
- Employees, contractors, administrators, developers and other authorised users.
- Customers, organisations, tenants, partners and service providers, to the extent governed by applicable agreements.
- Personal data, operational records, mobility asset data, telemetry, documents, evidence, audit records and AI inputs/outputs.
- Third-party datasets, open-source software, commercial software, models, prompts, documents and other incorporated assets.
- Development, test, staging, production, backup and disaster-recovery environments.

Where a contract, applicable law or binding regulatory requirement imposes a stricter rule, the stricter applicable requirement takes precedence. Conflicts must be referred to the designated legal, privacy or security owner; teams must not resolve legal uncertainty by assumption.

## 3. Policy principles

1. **Lawful and defined purpose:** process information only for a documented and authorised purpose.
2. **Data minimisation:** collect and retain only what is necessary.
3. **Accuracy and provenance:** record source, time, transformations and uncertainty where relevant.
4. **Least privilege:** grant access only to people and services that need it.
5. **Tenant separation:** enforce tenant boundaries at every applicable access layer.
6. **Privacy and security by design:** consider risks before collection, integration or feature release.
7. **Rights before reuse:** verify permission and licence scope before using external material.
8. **Human accountability:** do not delegate legal, safety-critical or high-impact accountability to an AI model.
9. **Transparency:** explain relevant data uses, limitations and automated processing to affected users where required.
10. **Lifecycle control:** govern information from collection through deletion and backup expiry.
11. **Evidence-based claims:** do not describe proposed or untested controls as implemented or certified.
12. **Continuous review:** reassess controls as products, data uses, laws and threats change.

## 4. Governance roles and accountability

Formal role holders must be appointed before this policy is treated as operational.

| Role | Proposed accountability |
|---|---|
| Executive sponsor | Approves governance direction, resources and risk appetite |
| Data Governance Owner | Maintains policy, standards, data register and exceptions |
| Data Owner | Approves purpose, classification, access and retention for a data domain |
| Data Steward | Maintains definitions, quality, provenance and issue resolution |
| Privacy Lead | Coordinates privacy assessments, rights handling and privacy controls |
| Security Lead | Owns security architecture, risk treatment and incident coordination |
| Service Owner | Ensures service-level implementation and evidence |
| AI Governance Owner | Oversees model, prompt, evaluation and AI-use controls |
| Legal / Compliance Reviewer | Reviews applicable legal, contractual and regulatory obligations |
| Tenant Administrator | Manages authorised tenant users and scoped access |
| Individual User | Uses data and systems only within granted authority |

One person may hold more than one role in a small organisation, but conflicts of interest and approval separation must be considered. A person must not approve their own high-risk exception without independent review.

## 5. Data inventory and classification

Every material data domain should be recorded in a data inventory.

### 5.1 Classification levels

| Level | Classification | Examples | Minimum handling |
|---|---|---|---|
| C0 | Public | Approved public product information | Integrity and publication review |
| C1 | Internal | Internal documentation and non-sensitive configuration | Authenticated access; controlled sharing |
| C2 | Confidential | Commercial records, non-public operational data, partner information | Need-to-know access, encryption and sharing approval |
| C3 | Restricted | Personal data, credentials, sensitive security records, high-impact confidential data | Strict access, enhanced monitoring, minimisation and approved retention |

The classification of a dataset must reflect its most sensitive relevant fields and context. Combining low-sensitivity fields can create a more sensitive record.

### 5.2 Data inventory minimum fields

Record:

- Data domain and dataset identifier.
- Description and business purpose.
- Data owner and steward.
- Source and collection method.
- Data subjects or affected parties, if any.
- Classification and sensitivity.
- Legal basis or other authority, where applicable.
- Contractual and licence restrictions.
- Systems, regions and processors involved.
- Access groups and tenant scope.
- Retention and deletion rule.
- Transfer and disclosure conditions.
- Quality and provenance requirements.
- Risk assessment and review date.

Unknown ownership, source or rights must be treated as a governance issue and escalated before use.

## 6. Data collection and lawful use

Before collecting or ingesting data, the responsible owner must document:

1. The specific purpose.
2. The minimum fields required.
3. The source and authority to collect.
4. The applicable legal basis, consent or contractual permission where relevant.
5. Notice and transparency requirements.
6. Whether sensitive or special-category data may be involved.
7. Expected recipients and processors.
8. Retention and deletion requirements.
9. Security and privacy risks.
10. Whether a privacy impact or other formal assessment is required.

Do not collect data merely because it is available. Do not infer permission from public accessibility, possession of a file, a partner relationship or an API being technically accessible.

Consent, where used, must be appropriately informed, specific, recorded and withdrawable where required. Consent must not be treated as the only possible legal basis; the appropriate basis depends on the actual processing and applicable law and must be reviewed by qualified personnel.

## 7. Data provenance, quality and integrity

For material records and derived outputs, preserve provenance appropriate to the use case:

- Originating source or source class.
- Collection timestamp and relevant time zone.
- Ingestion method and system.
- Schema and transformation version.
- Validation and quality status.
- Known gaps, conflicts or uncertainty.
- Human review or approval, where applicable.
- Links to supporting evidence and audit events.

Data quality states should be explicit, for example:

- RECEIVED
- VALIDATED
- INCOMPLETE
- CONFLICTED
- STALE
- REJECTED
- HUMAN_REVIEW_REQUIRED

These are proposed labels and must be aligned with implemented schemas before use.

Do not silently replace missing or conflicting data with generated values. Any imputation, normalisation or AI-generated enrichment must be identifiable as a transformation and must not be represented as source evidence.

## 8. Tenant isolation and access governance

AXIS is designed for multi-tenant use. Tenant separation must be enforced in application logic, API authorisation, database access, object storage, search, caches, background jobs, exports, telemetry and administrative tools.

Requirements:

- Every tenant-scoped object must have an explicit and validated tenant context.
- Authorisation must be checked server-side on every protected operation.
- Do not trust tenant identifiers supplied by a client without verifying membership and scope.
- Enforce least privilege through roles and, where needed, attribute-based policy.
- Deny access by default where membership or permission is absent or ambiguous.
- Test read, update, delete, search, export and background-job isolation.
- Prevent cache keys, logs and analytics from causing cross-tenant disclosure.
- Record privileged access and tenant administration events.
- Define and review break-glass access, including approval, time limit and audit.
- Do not use support access as an unrestricted bypass of tenant boundaries.

Cross-tenant access is permitted only where a documented product function and explicit authority require it, with purpose limitation, minimum disclosure, appropriate approval and auditability.

## 9. Identity, authentication and account recovery data

Identity data and authentication secrets require restricted handling.

- Store passwords only using an appropriately reviewed password-hashing scheme and parameters.
- Never log or expose passwords, password-reset tokens, MFA secrets, recovery codes, private keys or active session tokens.
- Protect session identifiers and authentication artefacts from browser, log, cache and telemetry leakage.
- Apply appropriate MFA and privileged-access controls.
- Rate-limit authentication and recovery flows.
- Make account recovery auditable and resistant to enumeration and replay.
- Define session expiry, revocation and device/session management rules.
- Restrict identity exports and administrative queries.

### 9.1 Global password-reset policy

The approved product-policy behaviour is:

A successful global password reset changes the account-wide credential and invalidates that account's sessions across all tenants.

Implementation must be atomic or have a reviewed consistency and recovery design. The system must not report success if the required global session invalidation has not completed according to the approved semantics. Failure states must be visible to authorised operators without exposing secrets.

This policy approval does not establish that the current SQL function, application flow, transaction handling, privileges or session checks are secure. Independent database and application security review and executable tests remain mandatory.

## 10. AI processing and automated decision support

AI features must operate within documented data permissions, security boundaries and product limitations.

### 10.1 Approved-use controls

Before a data domain is used in an AI feature, document:

- The AI purpose and expected benefit.
- Input data categories and source permissions.
- Whether personal or confidential data is involved.
- Model/provider and processing location, where known.
- Whether prompts or outputs are retained by the provider.
- Whether data may be used for provider training or service improvement.
- Access, transfer, retention and deletion arrangements.
- Human review requirements.
- Known limitations, bias and error risks.
- Evaluation approach and monitoring plan.

Use only providers and configurations whose contractual terms and settings are suitable for the intended data. If provider data handling is unclear, do not send confidential or personal data until clarified and approved.

### 10.2 Model and output boundaries

- Treat model output as generated content, not verified source evidence.
- Identify estimates, predictions, recommendations and verified facts distinctly.
- Preserve source references where retrieval or evidence is used.
- Validate structured output before downstream use.
- Do not allow model-generated instructions to expand permissions.
- Require policy checks before tool use or external actions.
- Require human approval for designated high-impact actions.
- Maintain model, prompt-template and configuration version references where appropriate.
- Provide a route to challenge or review consequential outputs where required.

AI must not be represented as replacing qualified human judgement, certified testing, manufacturer safety controls or statutory decision-makers.

### 10.3 Prompt and retrieval data

Retrieved documents, Skill metadata, user content and external sources must be treated as untrusted input. Apply access control before retrieval and again before disclosure. Prompt injection must not override system policy, permissions or tenant boundaries.

Do not use private tenant content to answer another tenant's query. Do not place secrets or unnecessary personal data into prompts, embeddings, vector indexes or model context.

## 11. External datasets, software, models and content licensing

No external asset may be incorporated solely because it is downloadable or publicly accessible.

Before use, verify that the licence or written permission clearly permits the intended activity, including commercial use where applicable.

This applies to:

- Datasets and telemetry samples.
- Source code, libraries and SDKs.
- AI models, weights and model APIs.
- Prompts, templates and evaluation sets.
- Standards extracts and technical documents.
- Images, diagrams, manuals and training content.
- Third-party Skills and agent packages.
- Maps, geospatial data and reference catalogues.

Record:

- Rights holder and source.
- Exact licence or written permission.
- Commercial use and redistribution rights.
- Modification and derivative-work permissions.
- Attribution and notice obligations.
- Share-alike, copyleft or source-disclosure requirements.
- Field-of-use and geographic restrictions.
- Version, checksum and approval.
- Expiry, revocation and review conditions.

If rights are unclear, exclude the material until written permission or a suitable licence is obtained. Do not assume that a permissive-looking repository, public website or API grants unrestricted commercial rights.

## 12. Data sharing, disclosure and international transfers

Data sharing must have a defined purpose, recipient, scope and authority.

Before sharing externally, confirm:

- The recipient's identity and role.
- The data owner's approval.
- The legal and contractual basis.
- The minimum data required.
- Confidentiality and security obligations.
- Permitted onward sharing and use.
- Retention and deletion obligations.
- Transfer location and applicable cross-border requirements.
- Incident notification and audit arrangements.

Use approved agreements and transfer mechanisms where required. Do not share personal, restricted or confidential data through public repositories, personal email, unapproved messaging tools or public issue trackers.

Cross-border processing and transfers require jurisdiction-specific legal review. This policy does not determine which transfer mechanism is legally sufficient in any particular jurisdiction.

## 13. Data retention, archival and deletion

Each data domain must have an approved retention schedule based on purpose, law, contract, operational need and risk.

Requirements:

- Define retention periods before production collection begins.
- Retain personal and confidential information only as long as necessary.
- Delete or irreversibly anonymise data when the approved purpose and retention period end, subject to lawful preservation requirements.
- Apply deletion to primary stores, indexes, caches, replicas and downstream processors as applicable.
- Document backup expiry and restoration controls.
- Ensure restored backups do not silently reintroduce data that was validly deleted; apply deletion records or equivalent controls after restoration.
- Preserve records under a valid legal hold only within the scope and period of that hold.
- Record deletion requests, approvals, execution and exceptions.
- Verify deletion outcomes using proportionate evidence.

Deletion from active systems may not immediately remove data from immutable backups. The retention schedule must explain backup expiry and any restoration-time deletion process.

## 14. Individual privacy rights and requests

Where applicable law grants rights to individuals, AXIS processes must support the organisation's ability to identify, assess and respond to valid requests.

Potential request types include:

- Access to personal data.
- Correction or rectification.
- Erasure or deletion.
- Restriction of processing.
- Objection.
- Data portability.
- Withdrawal of consent where consent is the basis.
- Review of certain automated decisions.

Requests must be identity-verified proportionately, logged, routed to the privacy owner and handled within applicable legal deadlines. Do not disclose another person's data in response to a request. Exceptions and refusals must be reviewed and documented by qualified personnel.

This policy does not define universal legal deadlines or determine which rights apply in every jurisdiction.

## 15. Data breach and privacy incident management

A suspected data breach, unauthorised disclosure, loss, alteration or access must be reported promptly through the approved incident process.

Response should include:

1. Triage and incident classification.
2. Containment and access restriction.
3. Preservation of relevant evidence.
4. Assessment of affected data, tenants and individuals.
5. Assessment of likely consequences and ongoing risk.
6. Engagement of privacy, security, legal and service owners.
7. Notification assessment under applicable laws and contracts.
8. Remediation and recovery.
9. Documented closure and corrective actions.

Do not delay internal escalation while attempting to determine whether an event legally qualifies as a reportable breach. External notifications must be made by authorised personnel following legal review.

## 16. Data in development, testing and analytics

- Use synthetic data by default.
- Do not copy production data into development or test environments without documented exceptional approval, legal basis and safeguards.
- Mask or pseudonymise data where appropriate; pseudonymised data may still be personal data.
- Keep test and production credentials separate.
- Prevent test data from being sent to real customers or operational endpoints.
- Avoid using production personal data in analytics, demos, screenshots or support tickets.
- Ensure fixture sources and licences are recorded.
- Remove temporary extracts and test exports according to their retention rules.

Synthetic data must be clearly labelled and must not be presented as real operational evidence.

## 17. Security controls and minimum safeguards

Technical controls must be selected through threat modelling and risk assessment. The proposed minimum baseline includes:

- Encryption in transit and at rest.
- Centralised, controlled secrets management.
- Strong authentication and privileged access management.
- Role- and attribute-based access controls where appropriate.
- Tenant isolation and server-side authorisation.
- Secure development and code review.
- Vulnerability and dependency management.
- Secure configuration and hardened infrastructure.
- Logging, monitoring and incident response.
- Backup, restore and disaster-recovery testing.
- Data loss prevention proportionate to risk.
- Secure deletion and media disposal.
- Supplier and processor security review.

A control is not considered implemented merely because it appears in this policy. Each control requires an owner, implementation evidence, testing and review.

## 18. Supplier and processor governance

Before a third party processes AXIS data or provides a material service, assess:

- Service purpose and data categories.
- Security controls and assurance evidence.
- Privacy terms and processor obligations, where applicable.
- Data locations and subprocessors.
- Retention, deletion and backup practices.
- Incident notification and cooperation.
- Access control and support access.
- Vulnerability management and business continuity.
- Data export and exit arrangements.
- Contract termination and deletion evidence.

Do not send restricted data to a supplier until the relevant legal, security and privacy approvals are complete.

## 19. Exceptions and policy enforcement

Exceptions must be:

- Written and linked to a specific requirement.
- Limited to the smallest scope and shortest period.
- Supported by a risk assessment.
- Approved by the data owner and relevant security/privacy owner.
- Assigned an accountable remediation owner.
- Given an expiry date and review condition.
- Recorded in an exception register.

No exception may authorise unlawful processing or use of assets where rights are not established. Critical security requirements may require additional executive approval.

Policy violations may result in access suspension, service restriction, investigation and other actions under applicable organisational procedures and agreements.

## 20. Training and awareness

People with access to AXIS data or systems should receive role-appropriate training covering:

- Data classification and handling.
- Privacy and confidentiality.
- Tenant isolation and access control.
- Secure use of AI and external tools.
- Licensing and provenance.
- Incident reporting.
- Retention and deletion.
- Phishing, credential and secret protection.

Training completion should be recorded for roles where it is required. Training does not replace technical controls.

## 21. Review, audit and continuous improvement

The policy owner should review this policy at least annually and after material changes, including:

- New data categories or processing purposes.
- New AI providers, models or external integrations.
- New jurisdictions or cross-border transfers.
- Significant security or privacy incidents.
- Material product architecture changes.
- Changes in applicable law or contractual requirements.

Audits should sample access grants, data inventories, retention, deletion, licences, AI processing, supplier controls and incident records. Findings must have owners, due dates and closure evidence.

## 22. Policy implementation checklist

- [ ] Appoint policy owner, data owners and privacy/security leads.
- [ ] Build and approve the data inventory.
- [ ] Classify data domains and establish handling rules.
- [ ] Document purposes and legal/contractual authority.
- [ ] Define tenant isolation and access-control tests.
- [ ] Approve identity and recovery handling.
- [ ] Inventory AI providers, models and data flows.
- [ ] Review third-party data, software and model licences.
- [ ] Define sharing and international-transfer approval.
- [ ] Approve retention and deletion schedules.
- [ ] Establish privacy request and breach workflows.
- [ ] Review suppliers and processors.
- [ ] Implement security controls and evidence collection.
- [ ] Train relevant personnel.
- [ ] Conduct independent review and record outstanding risks.

The checklist is a proposed implementation aid. It must not be marked complete without supporting evidence.

## 23. Related repository documents

- `docs/engineering/AXIS-MIB-005-v5.0.md`
- `docs/engineering/AXIS-CICD-001-v1.0.md`
- `docs/operations/AXIS-OBS-001-v1.0.md`
- `docs/security/PHASE-1-SECURITY-AND-THREAT-MODEL.md`
- `services/identity/migrations/001_initial_identity_registry.sql`
- `standards/skill-manifest/skill-manifest.schema.json`
- `standards/api-contracts/openapi.yaml`
- `tests/automated/TEST-DATA-AND-FIXTURES-STRATEGY.md`

---

## 24. Approval record

| Approval role | Name | Decision | Date |
|---|---|---|---|
| Executive sponsor | To be assigned | Pending | Pending |
| Data Governance Owner | To be assigned | Pending | Pending |
| Privacy reviewer | To be assigned | Pending | Pending |
| Security reviewer | To be assigned | Pending | Pending |
| Legal / Compliance reviewer | To be assigned | Pending | Pending |

**Document control:** AXIS-DG-001 v1.0  
**Status:** Proposed Data Governance, Privacy and Information Security Policy. It becomes an operational policy only after formal approval, assignment of accountable owners and implementation of the required controls.
