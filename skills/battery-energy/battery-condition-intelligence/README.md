# AX-BAT-04 — Battery Condition Intelligence

Version 0.1.0 · Draft reference implementation

This package keeps **SOC (State of Charge), SOH (State of Health), and SOP (State of Power)** separate and records their supplied values, units, methods, timestamps, sources and uncertainty.

## Run tests
From this directory:
`python -m unittest discover -s tests -v`

## Important boundaries
This is not a battery estimator, BMS replacement, diagnostic instrument, safety assessment, certification or fitness-for-service decision. SOC/SOH percentage representation is syntactically bounded to 0–100; this is not a safety threshold. SOP values and units are preserved without a universal limit. Chemistry and application context are required but not used to infer a threshold.

The package has no persistence, live device/OEM integration, calibrated model, external network call or commercial-use permission.

## Repository-wide battery engineering verification

The repository's `AXIS Battery Skills Production Matrix` workflow runs the unit-test suite and JSON parsing checks for each of the 16 Battery & Energy Skill packages:

`.github/workflows/axis-battery-skills-production-matrix.yml`

A successful run is limited to those automated checks on the exact commit. It is not evidence of validated SOC/SOH/SOP accuracy, chemistry-specific performance, battery safety, OEM/BMS interoperability, independent security review or production approval. This package remains draft and informational-only until the applicable domain, security and operational release gates are independently evidenced.


## Security automation

The repository security workflow `.github/workflows/axis-battery-security.yml` runs CodeQL static analysis for Python and audits the pinned battery CI dependency requirements with `pip-audit`. These automated checks are limited in scope and do not replace a complete runtime dependency/SBOM review, threat model, tenant-isolation assessment, independent penetration test, or battery-domain safety validation.
