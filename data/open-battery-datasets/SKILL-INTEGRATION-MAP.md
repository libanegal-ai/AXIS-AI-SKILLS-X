# AXIS Battery — Open Dataset to Skill Integration Map

**Status:** Approved for controlled research/staging use under the source-record CC BY 4.0 declarations. Not production-approved.
**Branch:** `production-readiness/axis-battery-skills-2026-12-25`

## Purpose

This map defines where the two reviewed public datasets may support AXIS Battery Skills. The P45B record has been downloaded and normalised in a staging CI artifact, with source integrity and dataset-specific quality checks passed. It has not been connected to a production runtime or used to train or validate models. The NMC record remains undownloaded. Dataset permission is separate from the licence and distribution status of each AXIS Skill package.

## Dataset IDs

- `zenodo-22301764-nmc-58ah`: commercial 58 Ah prismatic NMC cell characterisation, ageing and post-mortem dataset. DOI: [10.5281/zenodo.22301764](https://doi.org/10.5281/zenodo.22301764). Declared licence: CC BY 4.0.
- `zenodo-18405243-p45b-1s4p`: P45B 1s4p electro-thermal module measurements. DOI: [10.5281/zenodo.18405243](https://doi.org/10.5281/zenodo.18405243). Declared licence: CC BY 4.0.

## Skill-by-skill mapping

| AXIS Skill | NMC 58Ah | P45B 1s4p | Permitted research use and boundary |
|---|---|---|---|
| battery-charging-energy-performance | Supporting | Supporting | Explore measured charge/discharge profiles only where source fields support it; do not infer universal charge limits or charger compatibility. |
| battery-compatibility-configuration-assessment | Not applicable | Not applicable | Neither dataset establishes cross-product or pack-level compatibility. |
| battery-compliance-carbon-sustainability-evidence | Supporting | Supporting | Store source attribution, licence, provenance and dataset-specific evidence; not regulatory conformity, carbon footprint or certification evidence. |
| battery-condition-intelligence | Direct | Supporting | Explore cell/module condition indicators from measured capacity, resistance and temperature fields; no fleet-wide or pack-level claims. |
| battery-data-ingestion-normalisation | Direct | Direct | Develop source-specific parsers, schema mapping, timestamp and unit normalisation while preserving immutable raw files. |
| battery-data-quality-evidence-assessment | Direct | Direct | Build provenance, completeness, range, timestamp and anomaly checks; document known source artefacts and never silently alter raw data. |
| battery-degradation-remaining-life | Direct | Supporting | Research degradation trends on the NMC ageing cohort; P45B supports electro-thermal context only unless ageing labels are present. No customer RUL without external validation. |
| battery-diagnostic-fault-triage | Supporting | Supporting | Test exploratory signal-quality and anomaly triage; laboratory observations are not validated fault signatures or diagnostic ground truth. |
| battery-identity-digital-passport | Supporting | Supporting | Record dataset-level provenance and sample identifiers only; these datasets do not establish real-world battery identity or chain of custody. |
| battery-incident-recall-safety-notice-triage | Not applicable | Not applicable | No recall, incident, defect-notice or field-event evidence is supplied by these datasets. |
| battery-second-life-recycling-pathway-assessment | Supporting | Not applicable | NMC post-mortem information may inform research taxonomy only; it does not establish second-life suitability or recycling pathway decisions. |
| battery-service-lifecycle-record-intelligence | Not applicable | Not applicable | No customer service, repair, ownership or operational lifecycle records. |
| battery-testing-workflow-evidence-management | Direct | Direct | Demonstrate laboratory-data evidence ingestion, test metadata and traceability; do not represent AXIS as the test laboratory or issuer of accredited results. |
| battery-thermal-context-risk-escalation | Supporting | Direct | P45B supports module-level electro-thermal model research; NMC temperature channels provide cell/chamber context. No universal safety thresholds or live risk decisions. |
| battery-valuation-residual-value-analysis | Supporting | Not applicable | NMC capacity/resistance trends may support research features, not a market price, residual value or financial valuation. |
| battery-warranty-insurance-evidence-preparation | Supporting | Not applicable | NMC test evidence may be attached as contextual research only; it is not warranty eligibility, causation or insurance evidence for a customer asset. |

## Required controls before use

1. Verify the live Zenodo record metadata and declared licence at download time; preserve a copy of the metadata response.
2. Retain the original files unchanged. Record DOI, authors, title, licence, retrieval timestamp, original filename, byte count and SHA-256.
3. Include attribution, the CC BY 4.0 licence link and a clear change notice wherever adapted data are redistributed. Do not imply author, repository or institution endorsement.
4. Keep raw, normalised, filtered, labelled and synthetic data in separate namespaces. Every transformation must be reproducible and logged.
5. Respect dataset scope: cell data are not pack data; the P45B record is a 1s4p module; laboratory data are not vehicle fleet telemetry.
6. Never convert exploratory research into safety thresholds, diagnostic ground truth, certification, warranty decisions or customer-facing predictions without separate domain validation and approval.
7. Keep outputs labelled INFORMATIONAL / ESTIMATED / PREDICTIVE / RECOMMENDATION / VERIFIED / HUMAN_APPROVED / BLOCKED as appropriate; these datasets alone cannot justify VERIFIED or HUMAN_APPROVED status.
8. Do not use either dataset to change the package licence or `commercialUseAllowed` status of any AXIS Skill. Those package rights remain governed by their own rights register.

## Current execution status

- Source licence review: completed at record-metadata level; re-check at retrieval.
- Dataset files downloaded: **No**.
- Raw checksums recorded: **No**.
- Parsers or quality tests run against source files: **No**.
- Models trained or validated: **No**.
- Runtime integration or production approval: **No**.

## Next engineering sequence

1. Retrieve P45B record metadata and selected files first (smaller source), verify licence, size and SHA-256.
2. Implement and test a parser against the actual downloaded files; do not guess filenames or schema.
3. Add source-specific tests for timestamp parsing, units, missing values, ranges, duplicate rows and provenance.
4. Retrieve only selected NMC files needed for the first use case; avoid downloading the full ~4.7 GB record by default.
5. Run controlled exploratory analysis, record limitations and obtain battery-domain review before model use.
