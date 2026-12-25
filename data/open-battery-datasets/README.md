# AXIS Open Battery Dataset Registry

**Overall status:** Research/staging only. P45B staging ingestion and data-quality checks have passed. NMC data have not yet been downloaded. No dataset is production-approved model input.

## Approved source records

### 1. Commercial 58 Ah prismatic NMC cell characterisation and ageing

- Source: Medina et al., NEXTBMS dataset, Zenodo record 22301764
- DOI: https://doi.org/10.5281/zenodo.22301764
- Record: https://zenodo.org/records/22301764
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Scope: full-cell characterisation, calendar/cyclic ageing, teardown/post-mortem data, voltage/current/temperature time series, capacity, resistance and EIS.
- Reported size: approximately 4.7 GB. Selective download only; not downloaded in this execution.

### 2. P45B 1s4p electro-thermal module measurements

- Source: Plzák, Berta, Ürge & Baťa, FreeTwinEV, Zenodo record 18405243
- DOI: https://doi.org/10.5281/zenodo.18405243
- Record: https://zenodo.org/records/18405243
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0), confirmed in the record and the archive's LICENSE.txt.
- Scope: laboratory electro-thermal measurements of one module built from four Molicel INR21700-P45B cells in parallel.
- Downloaded archive: 30,268,251 bytes.
- MD5: `dea7c0e8c7146f517d71979ac546249d`
- SHA-256: `81a3fb83a4cc156c9df37c9d0f5926573b7fc8de227dc4c8e137358d185c1e37`
- CI result: [run 51695326393 — success](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51695326393).
- Staging result: 14 CSV runs normalised, 22,247 measurement rows, 30 canonical columns; 14 XLSX mirrors separately checked against their CSV counterparts.
- The raw ZIP and normalised CSV files are retained in the CI artifact `axis-p45b-staging-qa` (artifact ID 17812586759; expires 8 Jan 2027). They are not committed as binary repository files.

## Required attribution

For any reuse or redistribution, credit Plzák, M., Berta, Š., Ürge, A. & Baťa, M. (2026), *P45B 1s4p Battery Module Measurement*, Zenodo, DOI 10.5281/zenodo.18405243; link CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); and state that AXIS mapped source headers to canonical names while preserving source values and units. Do not imply author, Zenodo, university, project or funder endorsement.

## Skill integration map and adapter

See [SKILL-INTEGRATION-MAP.md](./SKILL-INTEGRATION-MAP.md), [skill-map.json](./skill-map.json), and [P45B-ADAPTER-SPEC.md](./P45B-ADAPTER-SPEC.md).

## Data-quality finding requiring review

The source protocol specifies a 70 °C cell-surface stop condition. Run ID_13 contains a cell-1 TH20 reading of 346.192087 K (73.042087 °C) at t=2720 s, while current is approximately -0.00824 A. This is retained and flagged for qualified battery-domain review. It must not be silently clipped, removed or treated as a universal safety threshold.

## AXIS ingestion controls

1. Re-check the Zenodo record licence at every retrieval; fail closed if it is not CC BY 4.0.
2. Preserve raw source archives immutably; record DOI, licence, attribution, retrieval time, source filename, size, MD5 and SHA-256.
3. Keep raw, canonical, filtered, labelled and synthetic data separate. Record every transformation.
4. Retain source units and source sign convention; document any future conversions.
5. Treat this as one laboratory 1S4P module, not an EV pack, fleet telemetry or per-cell current data.
6. Do not derive universal safety thresholds, certification, warranty eligibility or customer-facing predictions from this dataset alone.
7. Require qualified battery-domain review and independent validation before any model training or customer-facing use.

## Current execution status

- P45B record licence and embedded licence file: verified CC BY 4.0.
- P45B archive download, source size, MD5, SHA-256 and ZIP CRC: passed in CI.
- P45B CSV parsing/normalisation: passed for all 14 runs and 22,247 rows.
- P45B CSV/XLSX mirror comparison: 14/14 matched in a separate verification pass.
- P45B raw + normalised staging artifact: uploaded to GitHub Actions; temporary retention.
- NMC dataset: not downloaded or parsed.
- Models trained or validated: no.
- Runtime production integration and production approval: no.
- AXIS Skill package rights: unchanged; dataset licence does not grant package distribution rights.
