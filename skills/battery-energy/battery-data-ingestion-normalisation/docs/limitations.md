# Limitations

- Accepts structured JSON observations only; no file, CAN, proprietary BMS or streaming adapters.
- Conversion is limited to the explicit table in `src/ingestion.py`.
- Unsupported parameter/unit pairs remain unconverted.
- No physical plausibility, calibration, sensor accuracy, completeness or source authenticity is checked.
- No interpolation, resampling, aggregation, deduplication or outlier removal.
- No battery thresholds, SOC/SOH prediction, safety or condition assessment.
- No persistence or live integration.
