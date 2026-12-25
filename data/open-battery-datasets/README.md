# AXIS Open Battery Dataset Registry

Status: research/staging ingestion only. These records are not production-approved model inputs.

## Approved source records

### 1. Commercial 58 Ah prismatic NMC cell characterisation and ageing

- Source: Medina et al., NEXTBMS dataset, Zenodo record 22301764
- DOI: https://doi.org/10.5281/zenodo.22301764
- Record: https://zenodo.org/records/22301764
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Scope: full-cell characterisation (3 cells), accelerated ageing (41 cells), teardown/post-mortem material, time-series voltage/current/cell temperature/chamber temperature, capacity and resistance summaries, EIS.
- Important parsing notes: reconstruct timestamps from the first absolute timestamp and subsequent elapsed-second increments; strip header whitespace; decode UTF-8; preserve sign convention (positive current = charge); filter/flag physically implausible voltage spikes only under a documented quality rule. Do not silently overwrite raw data.
- Size reported by Zenodo: approximately 4.7 GB. Download only selected files when needed.

### 2. P45B 1s4p electro-thermal module measurements

- Source: Plzák, Berta, Ürge & Baťa, FreeTwinEV, Zenodo record 18405243
- DOI: https://doi.org/10.5281/zenodo.18405243
- Record: https://zenodo.org/records/18405243
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Scope: laboratory electro-thermal measurements of a module made from four Molicel INR21700-P45B cells in parallel; intended for calibration/validation of electro-thermal models and module digital twins.
- Size reported by Zenodo: approximately 30.3 MB.
- Boundary: this is a 1s4p module dataset, not per-cell current telemetry and not an EV battery pack safety certification.

## Required attribution

When redistributing or adapting either dataset, include the authors, dataset title, DOI/source link, CC BY 4.0 link (https://creativecommons.org/licenses/by/4.0/), and a clear statement of changes. Do not imply that the authors, Zenodo, NEXTBMS, FreeTwinEV, or their institutions endorse AXIS.

## Skill integration map

See [SKILL-INTEGRATION-MAP.md](./SKILL-INTEGRATION-MAP.md) and [skill-map.json](./skill-map.json) for the dataset-to-16-Skill applicability matrix. The map distinguishes direct, supporting and not-applicable use; it does not claim runtime integration or production validation.

## AXIS ingestion controls

1. Fetch source metadata and verify the declared licence before downloading.
2. Keep original files immutable; calculate SHA-256 and record source filename, byte size, DOI, retrieval time, licence and attribution.
3. Store transformed/cleaned data separately with reproducible transformation logs.
4. Mark observations, derived labels, synthetic examples and model outputs as distinct data classes.
5. Treat these sources as cell/module laboratory evidence, not proof of vehicle-pack performance, universal thresholds, safety certification or production readiness.
6. Require technical review and dataset-specific validation before any model training or customer-facing output.

## Current status

- Licence review: source records declare CC BY 4.0.
- Files downloaded into AXIS repository: **No**.
- Dataset parsing and quality tests executed: **No**.
- Models trained or validated: **No**.
- Production approval: **No**.
