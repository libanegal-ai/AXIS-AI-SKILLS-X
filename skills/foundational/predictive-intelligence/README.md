# FND-006 — AXIS Predictive Intelligence

A proposed deterministic, read-only exploratory time-series baseline.

## What it does
- Validates one metric/entity numeric time series.
- Sorts timestamped observations and rejects duplicate IDs/timestamps.
- Requires at least three finite observations.
- Fits ordinary least squares against observation index.
- Returns slope, intercept, in-sample MAE, observed range and requested future-step projections.
- Blocks forecasting when declared use is safety-critical.

## What it does not do
It is not a trained or validated AI/ML model. It does not estimate calibrated prediction intervals, model seasonality, infer causal relationships, account for irregular sampling intervals or establish operational safety.

## Run
Python 3.10+:

```bash
python -m unittest discover -s tests -v
```

No third-party dependencies, network access, filesystem access or persistence are required by the reference implementation.

## Status
Draft 0.1.0. Test definitions and source files are not evidence of executed tests, deployment, model validation, security assurance or domain validation. Commercial rights remain pending.
