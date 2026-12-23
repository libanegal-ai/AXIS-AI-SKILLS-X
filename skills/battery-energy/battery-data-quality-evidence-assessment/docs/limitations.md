# Limitations

- Accepts only a bounded structured payload resembling AX-BAT-02 output.
- Does not inspect raw telemetry or independently fetch source records.
- Provenance checks compare declared references; they do not authenticate the source.
- Completeness percentage covers six required observation fields only; it is not a scientific data-quality score.
- Conflict detection is limited to same parameter and UTC timestamp with differing source value/unit.
- Freshness and future-time checks operate only when caller policy is supplied.
- No physical plausibility, calibration, uncertainty budget or sensor health assessment.
- No safety, SOC/SOH, diagnostics, predictive or compliance assessment.
