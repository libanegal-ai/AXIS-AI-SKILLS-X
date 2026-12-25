# AXIS P45B 1S4P dataset adapter specification

**State:** Staging ingestion and schema QA passed. Not production-approved.
**Source:** Plzák, Berta, Ürge & Baťa (2026), [P45B 1s4p Battery Module Measurement](https://doi.org/10.5281/zenodo.18405243), CC BY 4.0.

## Implemented ingestion

The CI adapter in `scripts/qa_p45b_dataset.py`:

1. Retrieves the live Zenodo record metadata.
2. Fails closed unless the record declares CC BY 4.0.
3. Downloads only the exact 30.3 MB source ZIP and verifies API-reported size and MD5.
4. Calculates and records SHA-256.
5. Verifies ZIP CRC and rejects unsafe archive member paths.
6. Reads the 14 source CSV measurement runs; checks exact source headers and units.
7. Validates numeric finite values, strictly increasing timestamps, SOC in [0, 100], positive voltage and positive absolute-temperature values.
8. Writes canonical CSV copies while preserving raw archive, source numeric tokens and original units.
9. Produces provenance, schema and per-run quality evidence.

The raw archive and normalised CSVs are stored as a temporary GitHub Actions artifact, not committed as binary files to the Git repository. See [the successful CI run](https://github.com/libanegal-ai/AXIS-AI-SKILLS-X/actions/runs/51695326393).

## Canonical 30-column schema

| Source field | Canonical field | Unit | Meaning |
|---|---|---|---|
| timesamp | timestamp_s | s | Source elapsed time; source spelling corrected in canonical header only |
| current | module_current_A | A | Total module current; retain sign |
| voltage | module_voltage_V | V | Module terminal voltage |
| SOC | soc_pct | % | Reported module state of charge |
| liquid_flow | coolant_flow_L_min | L/min | Coolant flow rate |
| temp_ambient | ambient_temp_K | K | Ambient temperature |
| temp_inlet | coolant_inlet_temp_K | K | Coolant inlet temperature |
| temp_outlet | coolant_outlet_temp_K | K | Coolant outlet temperature |
| temp_TH1…temp_TH10 | coldplate_TH1_K…coldplate_TH10_K | K | Ten cooling-plate temperature channels |
| temp_cell-1_TH20…TH22 | cell1_TH20_K…cell1_TH22_K | K | Three sensors on cell 1 |
| temp_cell-2_TH17…TH19 | cell2_TH17_K…cell2_TH19_K | K | Three sensors on cell 2 |
| temp_cell-3_TH14…TH16 | cell3_TH14_K…cell3_TH16_K | K | Three sensors on cell 3 |
| temp_cell-4_TH11…TH13 | cell4_TH11_K…cell4_TH13_K | K | Three sensors on cell 4 |

The source includes one units row after the header. The adapter validates it and excludes it from canonical measurement rows. Kelvin and amperes are retained; no silent unit conversion occurs.

## Protocol semantics

- The protocol test matrix uses discharge setpoints of -20, -40, -80 and -120 A and a charge setpoint of +15 A.
- Negative current denotes discharge; positive current denotes charge. This is source-specific experiment semantics, not a universal sign convention for all battery integrations.
- Coolant test settings include 5, 15 and 25 °C and flow rates of 0.1, 0.5 and 1.5 L/min.
- The 1S4P configuration has four parallel cells. Current and voltage are module-level; do not divide module current among cells or infer individual-cell current.

## QA results and flagged observation

- 14 CSV runs; 14 corresponding XLSX mirrors; 22,247 measurement rows; 30 columns per row.
- All 14 CSV/XLSX pairs were separately compared: headers, unit rows, row counts and numeric values matched within tolerance.
- All CSV timestamps were strictly increasing; numeric values were finite; no missing numeric cells were found.
- The protocol states a 70 °C cell-surface temperature stop condition. Run ID_13 contains a recorded cell-1 TH20 value of 346.192087 K (73.042087 °C) at t=2720 s, when current was approximately -0.00824 A. Preserve and flag this observation for qualified domain review. It is not a universal safety threshold and must not be silently clipped or removed.

Detailed checksums, run counts and ranges are in [P45B-INGESTION-EVIDENCE.json](./P45B-INGESTION-EVIDENCE.json).

## AXIS Skill applicability

- **Direct staging support:** data ingestion & normalisation; data quality & evidence assessment; testing workflow & evidence management; thermal context & risk escalation.
- **Supporting research context only:** charging/energy performance; condition intelligence; diagnostic triage; compliance/provenance evidence; identity/passport provenance; degradation/RUL context only where labels justify it.
- **Not supported by this dataset:** compatibility decisions, recalls/incidents, customer service history, second-life suitability, residual market valuation, warranty eligibility or insurance causation.

## Release boundary

This adapter is a reproducible staging data path, not a production service. No model has been trained, calibrated or validated. No physical battery has been tested by AXIS. No safety certification, pack-level inference, customer prediction, warranty decision or production approval is implied. Skill-package commercial distribution rights remain separate from the dataset's CC BY 4.0 licence.
