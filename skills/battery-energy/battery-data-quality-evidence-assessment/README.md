# AXIS Battery Data Quality & Evidence Assessment

**Skill ID:** `axis.battery.data-quality-evidence-assessment`  
**Version:** `0.1.0` · **Lifecycle:** Draft · **Execution:** Local deterministic Python reference

## Purpose
Assesses structure, provenance consistency, duplicate/conflicting observations, supported normalisation, timestamp quality and optional metadata coverage in a bounded AX-BAT-02-style payload.

## Caller-defined policy
Optional policy may specify `max_age_seconds`, `max_future_skew_seconds`, `minimum_completeness_percent`, `require_sensor_reference` and `require_quality_code`. These are caller policy settings, not universal battery rules. Without a freshness policy, no stale-data threshold is assumed.

## Findings
The Skill returns descriptive status, machine-readable finding codes and per-observation evidence records. It does not authenticate the source, prove sensor calibration, validate the truth of measurements or assess battery safety/condition.

## Run tests
```bash
python -m unittest discover -s tests -v
```

No third-party Python dependencies are required.

## Boundaries
No live ingestion, database, vendor/BMS/CAN protocol, device control, SOC/SOH estimate, fault diagnosis, safety certification or compliance conclusion. Human/domain expert review is required before consequential downstream use.

## Rights
Draft package; commercial use is not approved. No third-party datasets, standards text, protocol definitions or external content are included.
