# AX-BAT-04 — Battery Condition Intelligence

Version 0.1.0 · Draft reference implementation

This package keeps **SOC (State of Charge), SOH (State of Health), and SOP (State of Power)** separate and records their supplied values, units, methods, timestamps, sources and uncertainty.

## Run tests
From this directory:
`python -m unittest discover -s tests -v`

## Important boundaries
This is not a battery estimator, BMS replacement, diagnostic instrument, safety assessment, certification or fitness-for-service decision. SOC/SOH percentage representation is syntactically bounded to 0–100; this is not a safety threshold. SOP values and units are preserved without a universal limit. Chemistry and application context are required but not used to infer a threshold.

The package has no persistence, live device/OEM integration, calibrated model, external network call or commercial-use permission.
