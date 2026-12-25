# AXIS Battery — Verified Data Source Candidate Register
**Date:** 25 December 2026  
**Status:** Desk-researched source candidates; no provider relationship, data licence, API key, contract, ingestion, or approval is represented as completed.

This register supplements `THREE-BLOCKED-SKILLS-DATA-ACQUISITION-PLAN-2026-12-25.md`. It separates public technical access from permission for AXIS commercial use. Before integration, re-check current terms, API limits, privacy requirements, and the rights to retain, transform, display, export and commercialise derived outputs.

## A. Compatibility & Configuration Assessment

### Candidate A1 — About:Energy Voltt Cell Library
- Public product page: https://voltt.aboutenergy.io/cell-library
- Provider describes a library of approximately 600 commercial lithium-ion cells, with manufacturer data and independently validated performance datasets.
- Potential use: discovery and comparison of cell-level technical specifications; useful as a candidate source for a limited cell-data pilot.
- Not sufficient by itself: pack/BMS/charger compatibility, firmware combinations, manufacturer approval, system-level configuration or current controlled revisions.
- Next action: request written confirmation of API/bulk access, commercial SaaS use, storage/caching, derived calculations, customer display/export, attribution, update cadence and per-record provenance.

### Candidate A2 — Lemonergy Data API
- API documentation and plans: https://www.lemonergy.com/data/api
- Provider documents product search for cells, modules, packs and systems, specifications with source context, comparison endpoints and paid API access.
- Published page lists a €9/month Data API tier with 10,000 requests/month; this is an access price, not proof of a licence to redistribute source data or provide it as an AXIS commercial feature.
- Potential use: integration prototype and traceable source-context evaluation.
- Next action: obtain the current contract/terms and explicit written confirmation covering AXIS multi-tenant commercial SaaS, persistent storage, transformed/derived outputs, customer-facing display/export and any sublicensing restrictions.

### Candidate A3 — Direct manufacturer / authorised distributor agreements
- Preferred source for definitive compatibility matrices, exact model revisions, charger/BMS combinations, firmware restrictions, product bulletins and withdrawals.
- No single universal public database was verified that establishes all these relationships.
- Next action: start with a limited set of named battery, charger and BMS manufacturers selected by AXIS product scope; request controlled technical-document access and written permission for commercial processing and display.

**Recommendation:** Evaluate A1 and A2 as candidate cell-specification catalogues, but do not use either to infer system compatibility. Obtain OEM-controlled compatibility matrices for any positive compatibility result.

## B. Incident, Recall & Safety Notice Triage

### Candidate B1 — NHTSA Recalls API and datasets
- Official datasets and API documentation: https://www.nhtsa.gov/nhtsa-datasets-and-apis
- NHTSA documents recall lookup by vehicle year/make/model and campaign number; its recall dataset covers US vehicles and equipment, with daily data frequency described on the agency page.
- Potential use: vehicle-level recall campaign discovery and matching to affected vehicle models in the United States.
- Limitations: not a global battery-pack recall corpus; VIN/model-level matching does not automatically establish battery serial/lot applicability.
- Next action: build a source-specific prototype only after reviewing agency reuse conditions, API usage requirements and record-level fields; preserve NHTSA campaign identifiers and original notices.

### Candidate B2 — US CPSC Recalls API
- Official API information: https://www.cpsc.gov/Recalls/CPSC-Recalls-Application-Program-Interface-API-Information
- Official developer FAQ: https://www.saferproducts.gov/FAQs/FrequentlyAskedQuestions11
- CPSC describes machine-readable recall access in JSON/XML and provides public developer access. The FAQ describes recall fields such as recall number, company, product type, description, hazard, date and UPC where available.
- Potential use: consumer-product battery recalls, chargers and related equipment where the CPSC record actually covers the relevant product.
- Limitations: product coverage and identifiers vary; public incident reports may contain personal or sensitive details. Do not ingest victim age/sex, precise incident location or other personal data unless strictly necessary and legally authorised. Prefer recall records over personal incident details.
- Next action: document the applicable public-sector reuse terms, attribution and API conditions; conduct privacy review before considering incident-report ingestion.

### Candidate B3 — FDA Enforcement Reports / openFDA (scope-limited)
- Official Enforcement Reports: https://www.fda.gov/safety/recalls-market-withdrawals-safety-alerts/enforcement-reports
- openFDA device enforcement API: https://open.fda.gov/apis/device/enforcement/
- Potential use: only where battery-powered regulated devices or accessories fall within the relevant FDA recall record.
- Limitations: not a general battery recall database. Confirm source scope and applicable reuse conditions before inclusion.

### Candidate B4 — Manufacturer and regulator direct feeds
- Obtain manufacturer-issued battery safety notices, affected model/lot/serial ranges, remedy status and revisions directly from OEMs or authorised data providers.
- For markets outside the United States, identify the competent national regulator and its official notice service; do not assume one agency's dataset provides global coverage.
- Next action: request machine-readable feeds or written permission for controlled notice ingestion, update monitoring and customer display.

**Recommendation:** Start recall-source engineering with NHTSA and CPSC official endpoints as bounded, US-source pilots. Do not represent the combined result as globally complete, and do not infer “no recall” from no matching record.

## C. Service Lifecycle Record Intelligence

### Candidate C1 — Fleet and energy-storage operator data partnerships
- Source owners: fleet operators, bus/truck operators, stationary energy-storage operators and asset owners.
- Records: asset identity, operating hours/cycles, inspections, maintenance work orders, fault reports, repairs, component changes and service completion evidence.
- Access route: customer-authorised export or API integration under a data-sharing agreement and, where applicable, a data-processing agreement.
- Rights check: confirm the provider owns or controls each record and may lawfully authorise AXIS processing, retention, derived analytics and customer display.

### Candidate C2 — OEM-authorised workshops and service networks
- Source owners: manufacturers, authorised dealers, repair centres, warranty administrators and maintenance contractors.
- Records: work orders, inspection reports, battery replacement, parts, technician sign-off, warranty actions and firmware/configuration changes.
- Access route: bilateral partnership, OEM portal/API agreement or customer-authorised data export.
- Rights check: verify the workshop's authority to disclose OEM-confidential technical data and asset-linked customer information.

### Candidate C3 — Customer-owned maintenance systems
- Source owners: customers using CMMS, EAM, fleet-management, workshop-management or warranty systems.
- Records: asset registers, service schedules, work orders, inspections, repair histories and approved documents.
- Access route: customer API credentials, controlled file import or connector.
- Rights check: customer authority, tenant isolation, data minimisation, purpose limitation, retention/deletion and permitted use of third-party fields.

**Important:** No universal open dataset was verified that provides complete, authoritative battery serial-number-linked service histories across manufacturers and workshops. This Skill requires direct record-owner partnerships or customer-authorised imports. Do not manufacture lifecycle histories from generic public datasets.

## Source acceptance checklist

For every candidate, the AXIS data-governance owner must record:
1. Provider legal identity and evidence of authority to grant rights.
2. Current terms, signed agreement or explicit public-sector reuse terms.
3. Commercial SaaS permission and rights to process, transform, retain, cache and display.
4. Customer export/API permissions and sublicensing restrictions.
5. Data coverage, geography, identifiers, freshness and known gaps.
6. Privacy/security review and retention/deletion requirements.
7. Attribution and source revision requirements.
8. QA report, rejected-record log and named domain reviewer.

## Status decision

- **Compatibility:** candidates identified; no commercial licence or OEM compatibility matrix has been verified for AXIS. Remains `BLOCKED_MISSING_DATA`.
- **Recall:** official US source endpoints identified for bounded pilot evaluation; source coverage is incomplete and does not solve serial/lot-level evidence. Remains `BLOCKED_MISSING_DATA`.
- **Service lifecycle:** direct partnerships/customer-authorised records required; no universal open source identified. Remains `BLOCKED_MISSING_DATA`.

This register is desk research only. It does not assert that AXIS has contacted, contracted with, paid, connected to, or received data from any listed provider. A public API or low-cost subscription is not, by itself, permission to resell or redistribute the underlying dataset.
