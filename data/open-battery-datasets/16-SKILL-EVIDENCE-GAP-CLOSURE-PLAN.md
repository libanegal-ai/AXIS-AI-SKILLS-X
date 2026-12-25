# AXIS Battery — 16-Skill Evidence Gap Closure Plan

**Date:** 2026-12-25  
**Status:** Engineering plan for controlled research/staging; not production approval.  
**Branch:** `production-readiness/axis-battery-skills-2026-12-25`

## Evidence baseline

The latest successful CI measurement suite confirms selected-source ingestion, integrity, schema and descriptive-measurement checks for:
- NMC 58 Ah cell dataset, Zenodo DOI 10.5281/zenodo.22301764.
- P45B 1S4P module dataset, Zenodo DOI 10.5281/zenodo.18405243.

It does **not** establish model accuracy, safety, certification, customer-asset performance or production readiness. No model training or independent validation is recorded.

The P45B run ID_13 sensor `cell1_TH20_K` recorded **346.192087 K / 73.042087 °C**, above the source protocol's 70 °C stop condition. Preserve the raw observation, flag it, and route it to qualified battery-domain review. Do not suppress it or convert it into a universal threshold.

## Closure work by Skill

| # | Skill | Existing evidence | Required next evidence / test | Closure gate |
|---:|---|---|---|---|
| 1 | battery-charging-energy-performance | NMC/P45B charge-discharge traces; descriptive integration | Obtain calibrated reference-meter runs and documented charger profiles; reconcile independently measured Ah/Wh with source intervals; test sign convention, gaps and uncertainty | Independent benchmark error reported by chemistry/configuration; no universal charging claims |
| 2 | battery-compatibility-configuration-assessment | No compatible product/BMS matrix | Obtain manufacturer-authorised battery, charger and BMS datasheets across multiple products; encode chemistry, voltage, current, topology, connector and firmware constraints; test conflicting/unknown specifications | Manufacturer evidence traceable; unknown combinations abstain; domain review signed |
| 3 | battery-compliance-carbon-sustainability-evidence | DOI/licence/provenance only | Collect BOM, supplier declarations, manufacturing energy, transport, use-phase assumptions, end-of-life data, standards and emissions-factor sources; test completeness and attribution | Lifecycle boundary and factor sources disclosed; no conformity/carbon claim without required evidence |
| 4 | battery-condition-intelligence | NMC capacity/resistance/EIS and P45B measurements | Add repeated cells across documented SoH bands, reference capacity tests and independent expert labels; hold out entire cells for evaluation | Ground-truth provenance, per-cohort metrics and uncertainty; no fleet generalisation |
| 5 | battery-data-ingestion-normalisation | Selected NMC/P45B parser pipeline passed | Expand regression corpus to additional licensed formats; test schema drift, time zones, units, duplicate rows and deterministic re-runs | Reproducible parser tests across supported formats; raw data immutable |
| 6 | battery-data-quality-evidence-assessment | Structural QA passed with retained flags | Add independent review labels for flagged records; broaden sensor/source regression tests; test missingness, non-finite values, timestamp resets and outlier retention | Every flag traceable; no silent correction/deletion; reviewed exceptions documented |
| 7 | battery-degradation-remaining-life | NMC ageing traces | Obtain multiple cells/cohorts with explicit end-of-life criteria and independent capacity checks; evaluate grouped hold-out by cell, temporal leakage and uncertainty calibration | Held-out MAE/RMSE and calibration published; no RUL output until validated |
| 8 | battery-diagnostic-fault-triage | Signal anomaly/quality evidence only | Obtain controlled fault-injection bench data and confirmed fault labels; have experts adjudicate labels; separate sensor faults from cell faults | Precision/recall/F1 by fault class on held-out tests; abstain for unrepresented faults |
| 9 | battery-identity-digital-passport | Dataset sample IDs and source provenance | Obtain manufacturer-authorised serial/QR issuance, product identity, custody and issuer records; test duplicate identity, revocation, versioning and tamper-evident audit | Physical identity issuer and custody evidence verified; sample ID never presented as battery serial |
| 10 | battery-incident-recall-safety-notice-triage | No authoritative notice corpus | Ingest regulator/manufacturer recall notices and incident records with source URLs, dates, product/lot identifiers and authority metadata; test entity matching and duplicate handling | Source authenticity and lot match independently reviewed; all safety escalations human-approved |
| 11 | battery-second-life-recycling-pathway-assessment | NMC post-mortem research context | Obtain pack history, inspection, isolation status, capacity tests, chemistry/material assay and recycler acceptance criteria; test abstention on missing damage/history data | Qualified inspection and pathway criteria documented; no second-life safety suitability claim from cell research alone |
| 12 | battery-service-lifecycle-record-intelligence | No asset-linked service history | Obtain permissioned/anonymised serial-linked installation, usage, repair, firmware, ownership and warranty events; test ordering, duplicate and actor provenance | Asset-linked chronology with source/actor/time evidence and audit trail |
| 13 | battery-testing-workflow-evidence-management | Lab run/file traceability | Obtain instrument IDs, calibration certificates, controlled protocol versions, operator credentials and signed lab records; test immutable attachment and export integrity | Calibration/protocol/operator evidence complete; never imply AXIS is an accredited lab |
| 14 | battery-thermal-context-risk-escalation | P45B module thermal traces; one protocol exception | Preserve and investigate the 73.042087 °C observation; obtain sensor calibration, controlled thermal tests and chemistry/configuration-specific expert-reviewed criteria; test escalation and fail-safe abstention | Qualified domain sign-off; no universal threshold; no automated safety decision |
| 15 | battery-valuation-residual-value-analysis | NMC technical features only | Obtain time-stamped verified transactions, asset age/history, replacement cost, geography, warranty and resale outcomes; test time-based holdout and pricing error | Independent transaction benchmark and uncertainty; no monetary valuation from lab data alone |
| 16 | battery-warranty-insurance-evidence-preparation | Lab data usable only as contextual attachment | Obtain authorised warranty terms, policy wording, customer asset/service history, incident and claims-adjudication records; test missing-document disclosure and chronology | Evidence bundle only; coverage, causation and eligibility remain authorised human decisions |

## Data acquisition and rights controls

1. Use only datasets and records with documented permission for the intended research and commercial use. Public availability alone is not permission.
2. For each source, record owner/author, source URL or DOI, licence/permission, retrieval timestamp, original filename, checksum, permitted purpose, attribution and redistribution conditions.
3. Keep raw, normalised, derived, labelled and synthetic data in separate locations. Synthetic fixtures test software behaviour only and never count as empirical battery evidence.
4. Do not scrape restricted portals, bypass access controls, or assume regulator/manufacturer records may be republished. Use official APIs, open datasets or written permission.
5. Minimise personal/customer data; use anonymised or pseudonymised records under documented authority and retention controls.
6. Do not mark a Skill VERIFIED, safety-validated, certified or production-ready solely because a parser, contract test or CI workflow passes.

## Execution sequence

**Phase A — strengthen current evidence (Skills 1, 3–9, 11, 13, 15–16):** add source-specific validation tests and evidence-completeness checks; explicitly test abstention wherever ground truth or customer records are absent.

**Phase B — acquire missing authoritative evidence (Skills 2, 10, 12):** secure manufacturer compatibility specifications, official recall/incident notices and permissioned asset-linked lifecycle records before attempting domain conclusions.

**Phase C — thermal expert review (Skill 14):** investigate the P45B protocol exception and obtain qualified review before any risk-model work.

**Phase D — independent validation:** only after suitable labelled datasets and documented rights exist, run grouped hold-out evaluation, publish limitations and obtain independent domain review.

## Release gates

- All 16 Skills have passing software contract tests for their declared input/output schemas.
- Each Skill has source-specific tests and explicit abstention behaviour for missing or out-of-scope evidence.
- Empirical model claims have independent labelled validation, leakage controls, metrics and uncertainty reporting.
- Safety-sensitive behaviour has qualified domain review, human escalation and documented operating boundaries.
- Package code and dependency rights are separately cleared for intended commercial distribution.
- Security, privacy, operational monitoring, incident response and production deployment reviews are complete.

**Current release decision: NOT APPROVED FOR PRODUCTION.** This plan closes documentation and test-design gaps; it does not itself close empirical evidence gaps or grant release approval.
