---
name: "AXIS Predictive Intelligence"
description: "Produces bounded exploratory linear-trend projections from caller-supplied numeric time-series observations, with explicit data-quality and uncertainty limitations."
---

# FND-006 — Predictive Intelligence

**Skill ID:** `axis.foundational.predictive-intelligence`  
**Version:** `0.1.0`  
**Lifecycle:** draft; not approved for production or commercial distribution.

## Purpose
Provide a transparent, deterministic baseline for exploring whether a supplied numeric time series has a linear trend and projecting a small number of future steps. Report data sufficiency, fit diagnostics and limitations.

## Method in version 0.1.0
- Accept one metric for one entity and a sequence of timestamped numeric observations.
- Validate timestamps, finite numeric values and duplicate observation IDs/timestamps.
- Sort observations chronologically.
- Fit ordinary least squares against the observation index (not elapsed physical time).
- Report slope per observation, intercept, in-sample mean absolute error (MAE), observed range and forecast points.
- Require at least three observations. Mark fewer observations as insufficient and do not produce a forecast.

## Critical interpretation
This is an exploratory baseline, not a trained or validated predictive model. It assumes the supplied observations are comparable and sequentially meaningful. It does not model seasonality, irregular time intervals, causal drivers, structural breaks, missingness mechanisms or domain-specific physics. In-sample MAE is not a guarantee of future accuracy and is not a calibrated confidence interval.

## Do not use for
Safety thresholds, battery hazard decisions, aviation or railway safety, navigation, dispatch, medical decisions, maintenance release, financial commitments, regulatory conclusions or any other safety-critical/regulated decision.

## Human oversight
A qualified domain reviewer must assess data quality, applicability, validation design and decision consequences before any operational use. Safety-critical declared use is blocked from forecasting and requires human review.

## Privacy and rights
Minimise personal and precise location data. Host systems must enforce authorisation, tenant isolation, retention and deletion. No external data or third-party model is fetched. Commercial use and redistribution are not authorised pending documented rights review.
