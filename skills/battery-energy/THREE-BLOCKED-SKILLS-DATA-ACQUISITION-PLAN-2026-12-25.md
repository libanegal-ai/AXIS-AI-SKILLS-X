# Three Blocked Battery Skills — Data Acquisition & Closure Plan
**Date:** 25 December 2026  
**Repository:** AXIS-AI-SKILLS-X  
**Status:** Proposed execution plan — not evidence of data acquisition, licence, validation, or release approval.

## Purpose

This plan defines the lawful evidence needed to move the following Skills out of `BLOCKED_MISSING_DATA`:

1. `battery-compatibility-configuration-assessment`
2. `battery-incident-recall-safety-notice-triage`
3. `battery-service-lifecycle-record-intelligence`

A Skill remains blocked until the required source records have actually been received under documented permission, ingested and quality-checked, and reviewed by the appropriate qualified reviewer. Creating schemas, adapters, synthetic fixtures, or request templates does not close a data gate.

## Mandatory acquisition controls (apply to every source)

Before any production ingestion, obtain a signed agreement, licence, data-processing agreement, or other written permission from the rights holder that expressly covers the intended AXIS use. Verify:

- identity and authority of the data provider and its right to grant access;
- commercial use, internal processing, AI-assisted analysis and generation of derived outputs;
- storage, backups, retention, deletion, correction and refresh frequency;
- customer display, export and API delivery, and whether sublicensing or onward disclosure is permitted;
- permitted territories, user groups, volume/API limits, attribution and licence notices;
- restrictions on model training, benchmarking, reverse engineering, redistribution and confidential information;
- security requirements, breach notification, audit rights and termination consequences.

Do not scrape, copy, bulk-download, or republish public material unless its terms clearly permit the exact intended commercial use. Public availability is not a licence. Preserve source URL or document ID, provider, retrieval timestamp, licence version, attribution, permitted-use scope, revision and content hash for each ingested record. Quarantine unclear or conflicting rights. Keep confidential source documents access-controlled; expose only fields the agreement permits.

## Skill 1 — Compatibility & Configuration Assessment

**Blocked because:** authoritative manufacturer battery, charger, BMS and system configuration specifications and compatibility matrices are not yet present in the approved evidence set.

### Priority source routes
1. Direct manufacturer/OEM technical-data agreements and controlled partner portals.
2. Authorised distributors, integrators and service networks where the manufacturer permits onward use.
3. Test laboratories or certification/document providers, limited to records they are authorised to license.
4. Customer-owned technical files supplied under a customer agreement, with confirmation that the customer has the right to provide them and that AXIS may process them.

### Required minimum data
- Manufacturer, exact model/part number, product family and revision.
- Chemistry, cell/module/pack configuration, nominal and permitted voltage range, capacity and rated current/power where specified.
- Connector, polarity, communication protocol, pinout and firmware/software version where applicable.
- Charger model and supported charge profiles; BMS model/version and documented interface requirements.
- Explicit manufacturer compatibility statement or matrix, exclusions, operating conditions and source document reference.
- Effective date, superseded revision, geographic/market scope and change/withdrawal notice.

### Validation and release criteria
- Resolve every compatibility assertion to an exact product identifier and current source revision.
- Detect contradictory model numbers, firmware versions, voltage/current ranges and superseded documents.
- Require a manufacturer/authorised-source statement for positive compatibility; do not infer compatibility from matching voltage, connector or chemistry alone.
- Record unknown/unsupported combinations as `UNKNOWN` or `NOT_ESTABLISHED`, never as compatible.
- Have a qualified battery systems engineer review the data model, rules and representative positive/negative cases.
- Test stale-document handling and ensure an updated or withdrawn source invalidates affected results.

**Fallback:** provide document indexing and evidence-gap reporting only. Do not provide a positive compatibility recommendation without authoritative supporting evidence.

## Skill 2 — Incident, Recall & Safety Notice Triage

**Blocked because:** the approved corpus does not yet contain a sufficiently authoritative, searchable set of recall, incident and safety notices with product and lot/serial applicability.

### Priority source routes
1. Official regulator and market-surveillance notices, using their permitted APIs, feeds or explicit reuse terms.
2. Manufacturer/OEM recall and safety-notice feeds under a written data/API agreement.
3. Authorised importer, distributor and fleet safety-notification records where sharing is permitted.
4. Licensed specialist recall/safety data providers, after verifying provenance and redistribution/display rights.

### Required minimum data
- Issuing authority/manufacturer, notice ID, original notice and canonical source.
- Publication, effective, update and closure dates; current status and superseded notice link.
- Exact manufacturer, product family, model, part number and affected market.
- Lot, batch, serial-number range or date-code applicability, including explicit exclusions.
- Hazard/defect description, reported consequence, prescribed customer action and remedy.
- Evidence quality, source authority, retrieval time, revision and correction history.

### Validation and release criteria
- Preserve the original notice and distinguish issuer statements from AXIS summaries.
- Deduplicate notices without merging separate affected populations.
- Parse serial/lot ranges with tests for inclusive/exclusive boundaries and malformed identifiers.
- Require source confirmation before marking a notice active, closed or applicable to a specific asset.
- Route potential safety matches to a human reviewer; do not autonomously declare a battery safe, unsafe, recalled or not recalled.
- Establish a monitored refresh process, source-outage alerting, correction workflow and audit trail.
- Obtain safety/domain review of triage language, escalation thresholds and false-negative/false-positive test cases.

**Fallback:** show a clearly dated “no authoritative record found in connected sources” result, with source coverage limitations. Never interpret absence of a notice as proof that no recall exists.

## Skill 3 — Service Lifecycle Record Intelligence

**Blocked because:** authorised asset-linked service, repair, maintenance, ownership/custody and usage event records are missing.

### Priority source routes
1. Fleet operators and energy-storage operators that own or control their asset records.
2. OEM-authorised workshops, repair centres and maintenance networks.
3. Battery manufacturers, warranty administrators and authorised service providers.
4. Customers importing their own records, supported by a data-rights declaration and appropriate data-processing terms.

### Required minimum data
- Stable asset identifier (serial/pack ID), manufacturer, model and configuration.
- Event ID, event type, timestamp, time zone, source organisation and responsible technician/workshop identifier where permitted.
- Odometer, cycles, operating hours or usage measurements with units and measurement method.
- Inspection, diagnostic and test results with method, equipment, calibration status and report reference.
- Repair/maintenance action, parts replaced, firmware/configuration changes and relevant approvals.
- Custody/ownership transfer events only where legally authorised and necessary; minimise personal data.
- Provenance, record status, correction history, consent/authority basis and retention rule.

### Validation and release criteria
- Verify asset linkage and detect duplicate, impossible, out-of-order or conflicting events.
- Preserve original units and values; normalise only with traceable conversion metadata.
- Distinguish reported, imported, technician-entered and independently verified events.
- Do not infer missing service events or treat an incomplete history as a complete history.
- Apply data minimisation, role-based access, tenant isolation, retention/deletion controls and audit logging.
- Obtain workshop/fleet operations review and privacy/legal review before customer use.

**Fallback:** present a customer-provided partial timeline with explicit gaps and provenance labels. Do not claim a complete service history or verified ownership chain.

## Common ingestion and evidence pipeline

1. **Source registration:** provider identity, authority, agreement, scope, expiry, permitted purposes and contact.
2. **Secure intake:** malware/file validation, encryption in transit and at rest, least-privilege access.
3. **Immutable evidence capture:** retain source identifier, revision, retrieval timestamp, hash and permitted original.
4. **Normalisation:** map to versioned schemas while preserving raw values, units and source wording.
5. **Quality checks:** required fields, identifier validity, date/range checks, duplicates, contradictions and provenance completeness.
6. **Quarantine:** isolate rights-unclear, corrupt, conflicting, stale or out-of-scope records.
7. **Human review:** domain-specific reviewer signs off the sample, exceptions and rule interpretation.
8. **Controlled publication:** only permitted fields and approved derived outputs become available to AXIS customers.
9. **Monitoring:** source refresh, licence expiry, revoked notices, changed specifications, corrections and deletion requests.
10. **Audit:** retain an evidence-to-output trace so each result can be reconstructed and challenged.

## Delivery sequence and exit criteria

| Phase | Work | Exit evidence |
|---|---|---|
| 0 — Rights | Identify providers; obtain signed commercial-use and processing permissions | Provider authority and signed rights record for each source |
| 1 — Data contract | Agree schema, coverage, refresh, service levels and permitted outputs | Versioned data contract and sample records |
| 2 — Intake | Build source-specific connectors and secure ingestion | Reproducible ingestion logs and source hashes |
| 3 — QA | Run schema, provenance, coverage, contradiction and freshness tests | QA report with exceptions and remediation |
| 4 — Domain review | Qualified specialists review data and decision rules | Named reviewer, scope, findings and dated approval |
| 5 — Controlled pilot | Test on a limited, authorised dataset and user group | Pilot report, incident log and customer limitations |
| 6 — Release decision | Complete security, privacy, legal, operations and commercial gates | Explicit release approval by authorised owners |

## Required evidence pack per Skill

- Signed source agreement/licence and provider-authority record.
- Data dictionary, coverage statement, permitted-use matrix and refresh SLA.
- Sample source records with provenance and attribution.
- Ingestion and QA reports, including rejected/quarantined records.
- Domain-review report and limitations.
- Security/privacy assessment and retention/deletion procedure.
- Pilot results, known failure modes and customer-facing limitations.
- Final approval record and release version.

## Status rule

**Current status remains unchanged: all three Skills are BLOCKED_MISSING_DATA.** This plan is not proof that any provider has been contacted, any dataset acquired, or any permission granted. No Skill may be marked `PASS_DATA_PIPELINE`, `DOMAIN_REVIEWED`, or commercially cleared merely because this plan or its code has been committed.

The European Union Batteries Regulation (Regulation (EU) 2023/1542) is a useful reference for manufacturer technical documentation, battery identification, serial/batch traceability and recall/corrective-action responsibilities. Applicability must be assessed for the relevant product and market; this plan is not a legal opinion. See: https://eur-lex.europa.eu/eli/reg/2023/1542/2026-08-13/eng/
