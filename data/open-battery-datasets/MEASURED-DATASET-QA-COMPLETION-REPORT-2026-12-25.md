# AXIS Battery — Measured Dataset QA Completion Report

**Report date:** 25 December 2026  
**Branch:** `production-readiness/axis-battery-skills-2026-12-25`  
**Commit under test:** `604e0966bb3bb517c0127b2a0b15ed90f5bd5935`  
**Status:** Dataset ingestion and descriptive-measurement QA completed for the selected licensed research datasets. This is not battery model validation, safety validation, or production approval.

## 1. NMC 58Ah prismatic-cell dataset

- Source: Medina et al., Zenodo DOI [10.5281/zenodo.22301764](https://doi.org/10.5281/zenodo.22301764).
- Declared licence: CC BY 4.0.
- Workflow: [51697749581 — successful](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51697749581).
- Selected archives: 3.
- CSV files inventoried: 45.
- Structural malformed rows: 0.
- Numeric parsing flags: 4.
- Voltage values outside the QA screening range 0–5 V: 602,963; retained and flagged, not silently removed.
- Source archive MD5 checks, SHA-256 generation, archive member path checks, extraction, and CSV structure checks passed.
- Staging artifact: [axis-nmc-selected-staging-qa](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51697749581/artifacts/17813522685).
- Artifact SHA-256: `275b3ddd9a0a22e8837ee40cddcbb81d8d9e204e497ddcddafea123a6f4977ae`.
- Retention expiry shown by GitHub: 8 January 2027.

**Interpretation:** This confirms the selected NMC source files can be retrieved, provenance-checked, extracted, and structurally inventoried. The 602,963 voltage flags are not automatically faults: source documentation describes EIS connection/disconnection spikes. No ageing or remaining-useful-life model was trained or validated by this run.

## 2. P45B Molicel INR21700 1S4P module dataset

- Source: Zenodo DOI [10.5281/zenodo.18405243](https://doi.org/10.5281/zenodo.18405243).
- Declared licence: CC BY 4.0.
- Latest ingestion QA workflow: [51697749720 — successful](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51697749720).
- Measurement runs: 14.
- Measurement rows: 22,247.
- Columns: 30.
- CSV schema, timestamps, units, numeric fields, SOC range, source checksum and ZIP CRC checks passed.
- Descriptive sums across runs: charge 57.250191920648284 Ah; discharge 219.86823214302152 Ah; charge energy 222.8654673885138 Wh; discharge energy 743.6791564949153 Wh. These are sums across the 14 individual runs, not a single-cell or pack rating.
- Highest observed sensor temperature: 346.192086731001 K (73.042086731001 °C), Run ID_13, sensor cell1_TH20_K.
- This exceeds the source protocol's 70 °C stop condition. The observation remains retained and flagged for qualified domain review.

## 3. Evidence boundary and disposition

| Evidence area | Result |
|---|---|
| Licensed-source retrieval and provenance checks | PASS for selected subsets |
| NMC archive integrity and CSV structure | PASS |
| P45B archive integrity and CSV schema | PASS |
| P45B descriptive measurement calculations | Completed; protocol exception retained |
| NMC model training / independent validation | NOT PERFORMED |
| Battery safety or universal threshold validation | NOT PERFORMED |
| Live BMS, pack, fleet or instrument integration | NOT PERFORMED |
| Production approval | NOT APPROVED |

The NMC run performs ingestion and structural QA, not full electrochemical characterization or model fitting. P45B descriptive sums are run-level aggregates and must not be represented as a rated capacity or energy value. The 73.042 °C P45B observation must not be suppressed or generalized into a universal battery limit.

## 4. Next evidence required for the 16 Skills

- Compatibility: manufacturer battery, charger and BMS specifications plus compatibility matrices.
- Recall/incident triage: authoritative recall, incident and lot-level notices.
- Service lifecycle: asset-linked service, repair, ownership and usage records.
- Thermal escalation: qualified battery-domain review and chemistry/application-specific criteria.
- Remaining-life, condition and diagnostics: labelled ground truth, independent benchmarks, train/validation/test separation and documented model evaluation.
- Valuation, warranty, insurance and sustainability: real transaction, policy/claims, BOM, supplier and lifecycle-emissions evidence as applicable.

**Final statement:** The selected NMC and P45B dataset ingestion/measurement QA work is complete and reproducible in GitHub Actions. The 16 Skills are not thereby all functionally validated, safety validated, licensed for commercial distribution, or production-ready. No production release or PR merge is authorized by this report.
