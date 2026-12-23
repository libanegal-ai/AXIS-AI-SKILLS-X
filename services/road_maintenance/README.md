# AXIS Road Vehicle Predictive Maintenance & Failure Intelligence Engine

**Version:** 0.1.0  
**Status:** Proposed implementation baseline; CI-tested unit logic only.

## Purpose
A read-only deterministic trend-analysis component that produces maintenance review signals from historical, normalised vehicle observations under an explicit caller-supplied policy pack. It is not a calibrated failure-prediction model.

## Inputs
An authenticated AXIS principal with `road.maintenance.predict`, a tenant-local asset reference, historical observations with canonical value/unit and timezone-aware UTC timestamp, and a policy pack defining field, unit, minimum sample count, minimum time span, maximum sampling gap, trend direction, maximum rate per day, severity and rationale.

## Method
The engine checks policy coverage, fits a simple least-squares linear trend over elapsed days and emits a review signal only when configured direction and rate conditions are exceeded. Insufficient coverage is explicit and is never treated as healthy.

## Output semantics
- `review_required`: at least one policy emitted a signal at that severity.
- `signals_present`: one or more lower-severity signals.
- `no_configured_trend_signal`: no configured rule fired; not a health or safety clearance.
- `policy_coverage`: assessed / insufficient sample / insufficient time coverage.

## Safety and rights boundaries
No universal thresholds, failure probabilities, remaining-useful-life estimates, confirmed diagnosis, repair instructions, safety assessment or return-to-service decision. Policy approval and asset applicability are not independently verified. No vehicle actuation, OEM control, BMS/protection change, network access or third-party materials. Synthetic tests are not fleet evidence.

## Validation outstanding
Live PostgreSQL/RLS and authenticated service integration, representative labelled fleet data, sensor calibration, domain-specific policy approval, independent safety/security review, operational monitoring and deployment approval.
