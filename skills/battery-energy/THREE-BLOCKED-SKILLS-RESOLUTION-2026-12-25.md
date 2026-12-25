# AXIS Battery — Three Blocked Skills Resolution
Date: 25 December 2026
Owner: AXIS Ledger Lab Ltd (UK), as declared by the project owner
Status: Engineering resolution specification — implementation and external evidence acquisition still required

## Purpose
Resolve the three missing-data blockers without fabricating records, implying OEM approval, or treating an empty search result as proof of safety. This document defines minimum viable, rights-aware operating modes and the evidence needed to graduate each Skill. It does not claim that providers have been contacted, contracts signed, data received, or production approval granted.

## Shared controls (mandatory for all three Skills)
- Every record carries source organisation, source URL or document reference, acquisition timestamp, source publication/effective date when available, jurisdiction, product/asset scope, licence/permission basis, attribution text, content hash, parser/version, and review status.
- Store raw source material separately from normalised records. Preserve provenance and immutable ingestion/audit events.
- Enforce tenant isolation, least privilege, encryption in transit/at rest, retention/deletion policies, and purpose limitation.
- Reject or quarantine records with unclear rights, broken provenance, malformed identifiers, conflicting scope, or unsafe personal data.
- Distinguish NO_MATCH_IN_SOURCES_CHECKED from NO_RECALL, COMPATIBLE, or NO_SERVICE_HISTORY. Never infer a positive safety/compatibility conclusion from missing evidence.
- Expose evidence freshness, source coverage, confidence limitations, and human-review state in every result.
- External publication and commercial activation remain subject to project release gates and independent reviews.

## 1. battery-compatibility-configuration-assessment

### Resolution
Build a source-backed compatibility assessment, not an assumed universal compatibility database.

### Permitted input paths
1. OEM/manufacturer specification sheets and compatibility bulletins supplied under written permission or a licence that permits the intended commercial processing and customer display.
2. Customer-uploaded technical documents where the customer confirms authority to provide them and the contract permits processing.
3. Licensed data-provider API/feed only after written terms confirm commercial multi-tenant SaaS use, persistent storage/cache, derived outputs, customer display/export, attribution, update frequency, and sublicensing restrictions.
4. Technician-entered observations may be retained as unverified evidence, never upgraded to OEM approval.

### Normalised data model
- Battery manufacturer, model, chemistry, form factor, nominal voltage/capacity, electrical limits as stated by source, connector/pinout reference, mechanical envelope, thermal-management interface, BMS model/firmware, charger/inverter model/firmware, application/vehicle/ESS model and year/configuration.
- Compatibility relation: APPROVED_BY_OEM, DOCUMENTED_BY_SOURCE, CUSTOMER_ASSERTED, TECHNICIAN_OBSERVED, INCOMPATIBLE_PER_SOURCE, UNKNOWN.
- Evidence link, source revision, effective dates, conditions/exclusions, reviewer and review timestamp.

### Decision rules
- Return APPROVED_BY_OEM only when an applicable, current OEM source explicitly covers the exact configuration and conditions.
- Return INCOMPATIBLE_PER_SOURCE only where an applicable authoritative source explicitly states incompatibility.
- Otherwise return UNKNOWN / INSUFFICIENT_EVIDENCE; do not guess from matching voltage, connector, chemistry, or dimensions.
- Never provide instructions to bypass BMS, protection electronics, OEM interlocks, or charger safety limits.
- Require qualified human review for conflicts, modified packs, firmware uncertainty, or high-energy applications.

### Exit criteria
- At least one documented, rights-cleared OEM or licensed source integration with provenance and customer-display rights.
- Schema and API tests cover all relation states, stale documents, conflicting specs, unknown firmware and missing fields.
- Domain expert signs off interpretation rules; legal review approves data rights and claims.

## 2. battery-incident-recall-safety-notice-triage

### Resolution
Implement a jurisdiction-scoped public-notice aggregation workflow using official APIs, with a clear warning that coverage is not global or necessarily serial/lot complete.

### Initial sources
- NHTSA Recalls API: https://www.nhtsa.gov/nhtsa-datasets-and-apis
- CPSC Recalls API: https://www.cpsc.gov/Recalls/CPSC-Recalls-Application-Program-Interface-API-Information
- Add other national regulators and OEM safety-notice feeds only after source-specific terms, scope, and ingestion permissions are reviewed.

NHTSA recall lookup is organised around US vehicle/equipment recall records and vehicle make/model/year or campaign number; it does not prove battery lot/serial applicability. CPSC provides machine-readable public recall information. Do not represent either as a complete global battery incident register.

### Normalised data model
- Issuing authority, jurisdiction, notice/campaign identifier, notice type, manufacturer, product/vehicle model, affected date/model range, affected serial/lot/UPC when explicitly supplied, hazard description, remedy, publication/update dates, official source URL, source hash, ingestion time and status.
- Applicability: MATCH_EXACT_IDENTIFIER, MATCH_MODEL_SCOPE, POSSIBLE_MATCH_REVIEW, NO_MATCH_IN_SOURCES_CHECKED, OUT_OF_SCOPE, SOURCE_UNAVAILABLE.
- Keep incident personal data out of the initial recall ingestion path. If a future incident feed contains personal data, block ingestion until privacy/legal review and minimisation controls are approved.

### Triage rules
- Exact serial/lot match only when the notice explicitly provides the identifier and the submitted asset identifier is reliable.
- Model-level match is a warning requiring human confirmation; do not claim the specific battery is affected unless the notice scope establishes it.
- A zero-result query must display: “No matching notice found in the named sources checked at [time]. This is not confirmation that no recall or safety notice exists.”
- Any plausible match produces a precautionary escalation to the OEM/authority and qualified human reviewer. The Skill does not diagnose safety, clear an asset for use, or issue a recall determination.

### Exit criteria
- Scheduled ingestion, source health monitoring, deduplication, update/version handling, retry/backoff and audit logs tested.
- Jurisdiction and product coverage shown to users; stale/unavailable sources visibly flagged.
- Legal review of API terms, attribution, caching and display; safety/domain review of match and escalation rules.

## 3. battery-service-lifecycle-record-intelligence

### Resolution
Use customer-authorised, asset-linked records rather than searching for a universal public service-history corpus.

### Permitted input paths
1. Customer/fleet/operator CMMS, EAM, workshop or fleet-system export/API under a data-processing agreement and documented authority.
2. OEM-authorised workshop/service network integration under a written data-sharing agreement.
3. Warranty administrator or insurer records where the record owner authorises the intended processing.
4. Customer-uploaded service invoices, test reports and work orders, subject to customer authority and privacy review.
5. Manual entry by an authorised technician, clearly labelled as self-reported until supporting evidence is attached and reviewed.

### Normalised data model
- Tenant and asset ID; battery serial/pack ID; event ID/type; service date; odometer/cycle/energy context if supplied; workshop/provider; work performed; parts/firmware changed; test evidence; technician identity/role; source document; customer consent/authority reference; provenance and verification status.
- Verification states: SOURCE_SYSTEM_VERIFIED, DOCUMENT_REVIEWED, CUSTOMER_SUPPLIED_UNVERIFIED, TECHNICIAN_ATTESTED, CONFLICTED, REVOKED.
- Never merge records across tenants or infer ownership from a serial number alone.

### Data controls
- Collect only fields needed for the service/lifecycle purpose. Redact personal contact/payment details from uploaded documents where possible.
- Support access, correction, deletion/retention rules, export, and audit history according to contract and applicable law.
- Detect duplicate events and conflicting serial/date/provider details; quarantine conflicts for review.
- Missing history is displayed as HISTORY_NOT_PROVIDED, never as “no repairs” or “no incidents”.

### Exit criteria
- One pilot data-owner agreement and one end-to-end customer-authorised import path.
- Tenant isolation, consent/authority capture, document provenance, correction/deletion, duplicate detection and audit tests pass.
- Workshop/fleet domain review and privacy/legal review completed.

## Delivery sequence
1. Implement shared evidence/provenance and status contracts.
2. Build compatibility document/API ingestion and explicit UNKNOWN outcomes.
3. Build NHTSA/CPSC recall ingestion with coverage labels and safe no-match semantics.
4. Build service-history CSV/API/document import with customer authority and tenant isolation.
5. Add automated tests for rights failures, missing identifiers, stale sources, conflicts, no-match cases, revoked consent and source outages.
6. Obtain external source permissions, expert reviews, privacy/legal review and independent security review.
7. Reassess the three evidence statuses only after real source data and required approvals are recorded.

## Status truth
This resolution makes the Skills implementable in evidence-limited mode. It does not by itself remove BLOCKED_MISSING_DATA, prove any compatibility, establish complete recall coverage, create service records, or approve commercial/production release. Keep all three blocked for evidence-complete release until their individual exit criteria are met.
