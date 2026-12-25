# AXIS Battery & Energy Skills — External Evidence Closure Pack

**Prepared:** 2026-12-25  
**Company / declared IP owner:** AXIS Ledger Lab Ltd (United Kingdom)  
**Purpose:** Request, receive and review evidence needed to close external commercial-release gates.  
**Status:** Request templates only — no supplier, legal, privacy, domain, security or release approval is implied.

## Instructions

- Use one evidence record per source, dataset, agreement, test or review.
- Do not upload confidential, personal, customer or commercially sensitive records to a public repository. Exchange them through an approved private channel and record only a controlled reference, reviewer, date and integrity hash here.
- Verify the issuer, authority, scope, date, version, permitted use and any restrictions.
- Public availability is not permission. Do not use material commercially unless its licence or written permission clearly allows the intended use.
- Never mark a gate PASS until the accountable reviewer has examined the underlying evidence and recorded a decision.
- Keep customer telemetry and personal data out of AXIS until privacy, security and contractual controls are approved.

## A. IP ownership and contributor chain of title — G01

Request from the company records custodian:
1. Company incorporation and authority records relevant to ownership and licensing.
2. Signed founder/employee/contractor IP assignments or agreements for each contributor.
3. Written licences or permissions for any contribution not assigned to the company.
4. A contributor-to-package/file inventory covering all 16 Skills, prompts, schemas, documentation, tests, brand assets and build scripts.
5. A list of exclusions, third-party components and any disputed or unknown provenance.

Evidence record:
- Contributor / legal entity:
- Contribution and affected Skill/package:
- Agreement type and execution date:
- Rights granted (modify, host, sublicense, distribute, commercialise):
- Territory / duration / restrictions:
- Evidence reference (private vault ID):
- Reviewer and review date:
- Decision: OPEN / PASS / FAIL

## B. Third-party code, dependencies and assets — G02

For every direct and transitive dependency and bundled asset, collect:
- Exact name, version, source URL and file/path.
- SPDX licence identifier and the actual licence text or authoritative source.
- Copyright and NOTICE obligations.
- Attribution, source-offer, copyleft, patent, trademark and redistribution conditions.
- Whether used in hosted service, source distribution, binary/package distribution or marketplace delivery.
- Compatibility decision for each intended distribution channel.
- Exception/remediation record and reviewer.

Do not infer compatibility from a package name or automated SBOM alone. Review generated SPDX SBOM and actual notices; preserve required notices and source obligations.

## C. Dataset rights, provenance and attribution — G03

For each dataset:
- Dataset title, creator/provider, DOI or canonical source, version and retrieval date.
- Licence text and permitted commercial use.
- Required attribution, licence link and change disclosure.
- Files actually retained or shipped, with checksums.
- Any personal, confidential, export-controlled or restricted content.
- Confirmation that no source endorsement is implied.

Known selected datasets to re-check against their exact release versions:
- NMC ageing/characterisation dataset: DOI 10.5281/zenodo.22301764 (declared CC BY 4.0).
- P45B module measurements: DOI 10.5281/zenodo.18405243 (declared CC BY 4.0).

The dataset licences do not license AXIS code, brand, prompts or unrelated assets.

## D. Missing authoritative battery evidence — G06/G07

### D1. Compatibility Skill
Request from each relevant manufacturer / authorised supplier:
- Battery model, chemistry, cell/pack configuration and revision.
- Manufacturer-approved voltage/current/temperature operating specifications.
- Charger model and approved charging profile.
- BMS model, firmware and interface/specification documents.
- Explicit compatibility matrix and conditions/exclusions.
- Document issuer, revision, publication date and permission to use in a commercial software service.

### D2. Recall and incident Skill
Request from an authoritative regulator, manufacturer or licensed data provider:
- Official notice identifier, issuing authority, publication date and source URL.
- Affected manufacturer, model, serial/lot/batch ranges and production dates.
- Hazard/incident description and official remedy or action.
- Updates, superseded notices and withdrawal status.
- Data licence / written permission for commercial ingestion, storage, indexing and display.

### D3. Service lifecycle Skill
Request from an authorised fleet, workshop, OEM or service-data provider:
- Asset identifier and evidence of authority to share it.
- Service/repair event, date, work performed, parts and technician/provider identity.
- Odometer/usage/cycle context where lawfully collected.
- Ownership/custody transitions where relevant and authorised.
- Provenance, correction history, retention rules and commercial-use permission.
- Data minimisation and removal of personal data unless approved.

### D4. Thermal review
Qualified reviewer must assess the P45B source-protocol exception (73.042087 °C against the source protocol's 70 °C stop condition), sensor/context metadata, limitations and appropriate escalation wording. This is not a universal battery threshold and must not be converted into an autonomous safety decision.

### D5. Other predictive and decision-support claims
For condition, degradation/RUL, diagnostic, valuation, second-life, warranty, insurance, carbon and compliance outputs, require claim-specific reference labels, representative held-out data, chemistry/application boundaries, performance metrics, uncertainty/abstention behaviour, limitations and qualified sign-off. Do not market unvalidated predictions as verified outcomes.

## E. Privacy and customer legal documents — G04/G05

Before accepting customer data or charging:
- Data inventory and data-flow map, purposes and data categories.
- Applicable lawful basis and controller/processor roles determined by qualified counsel/privacy reviewer.
- Privacy notice, retention/deletion schedule and data-subject request process.
- Processor/subprocessor list and signed terms where required.
- Access control, tenant isolation, encryption, audit logging and incident/breach process.
- Customer licence, terms of service, acceptable-use policy, refunds/cancellation and liability terms.
- Clear limitations: AXIS complements BMS/OEM controls, accredited laboratories and qualified personnel; it does not certify safety or make autonomous safety decisions.

## F. Independent security assurance — G08

Commission an independent reviewer to assess:
- Threat model and trust boundaries.
- Authentication, MFA, authorisation, tenant isolation and privileged access.
- Secrets, key management, encryption and logging.
- API and application security, dependency vulnerabilities and software supply chain.
- Data export/deletion, backup access and incident response.
- Findings severity, remediation evidence and retest results.

CI security workflow success is not a substitute for independent assurance.

## G. Production operations — G09

Before production:
- Approved environment and deployment record.
- Configuration/secrets review and environment separation.
- Backup policy plus witnessed restore test and recovery objectives.
- Monitoring, alerting, audit logs and capacity/error dashboards.
- Incident response, escalation rota, support owner and rollback exercise.
- Availability/support commitments only where measured evidence supports them.

## H. Commercial operations — G10/G11

Before paid launch:
- Payment provider account approval and test transactions.
- Subscription metering, quotas, overage behaviour and cancellation.
- Tax/VAT treatment determined for target markets.
- Invoice, refund, chargeback and reconciliation procedures.
- Customer onboarding, support channel, response targets and escalation.
- Versioning, release notes, admin/user documentation and change management.
- Pricing tested with prospective buyers; do not present hypotheses as validated market prices.

## I. Final release authorisation — G12

The authorised release owner may record GO only after all mandatory gates are evidenced and approved. Record:
- Exact release commit SHA and artifact digests.
- Gate IDs and evidence references.
- Actual reviewer names, roles, decisions and dates.
- Known exceptions and accepted residual risks.
- Approved distribution channels and geographic scope.
- Rollback/withdrawal owner and release date.

A blank field is OPEN, not implicitly approved. Do not forge or pre-fill another person's approval.

## Gate closure register

| Gate | Evidence owner | Evidence reference | Reviewer | Status |
|---|---|---|---|---|
| G01 IP / chain of title | AXIS company records custodian | Pending | Legal reviewer | OPEN |
| G02 Third-party licences | Engineering / compliance | Pending | Software compliance reviewer | OPEN |
| G03 Dataset rights / attribution | Data steward | Pending | Data steward / legal | IN PROGRESS |
| G04 Customer legal terms | Legal counsel | Pending | Legal reviewer | OPEN |
| G05 Privacy / data governance | Privacy owner | Pending | Privacy reviewer | OPEN |
| G06 Domain validation | Battery-domain lead | Pending | Independent domain reviewer | OPEN |
| G07 Safety / claims review | Product + domain lead | Pending | Qualified safety reviewer | OPEN |
| G08 Independent security | Security owner | Pending | Independent security reviewer | OPEN |
| G09 Production operations | Operations owner | Pending | Production operator | OPEN |
| G10 Commercial operations | Finance / commercial owner | Pending | Commercial approver | OPEN |
| G11 Documentation / support | Product owner | Pending | Product approver | IN PROGRESS |
| G12 Final release authorisation | Authorised release owner | Pending | Authorised signatories | OPEN |

## Current release controls

- All 16 Skills remain `draft`.
- All 16 commercial-use flags remain `false`.
- No paid listing, public distribution or production release is authorised.
- The PR remains Draft and unmerged.
- This pack is a collection and review framework; it does not create permissions, certifications, legal opinions or approvals.

**Current decision: HOLD — NOT APPROVED FOR COMMERCIAL RELEASE.**
