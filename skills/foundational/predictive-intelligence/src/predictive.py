"""FND-006 deterministic exploratory OLS time-series baseline; not a validated model."""
from __future__ import annotations

import math
from datetime import datetime
from typing import Any, Dict, List, Mapping, Optional

SKILL_ID = "axis.foundational.predictive-intelligence"
SKILL_VERSION = "0.1.0"
MIN_OBSERVATIONS = 3
MAX_FORECAST_STEPS = 24
LIMITATIONS = [
    "Exploratory ordinary least squares baseline only; not a trained or validated model.",
    "Trend is fitted against observation index and does not account for irregular time intervals.",
    "In-sample MAE is not a calibrated prediction interval or future accuracy guarantee.",
    "Seasonality, causal drivers, structural breaks, missingness mechanisms and domain physics are not modelled.",
    "Forecast extrapolation may be unreliable; qualified human review is required.",
]


def _parse_time(value: Any, observation_id: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"timestamp for '{observation_id}' must be an ISO 8601 timestamp")
    candidate = value.strip()
    if candidate.endswith("Z"):
        candidate = candidate[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ValueError(f"invalid timestamp for '{observation_id}'") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"timestamp for '{observation_id}' must include a timezone offset")
    return parsed


def analyse_series(payload: Mapping[str, Any]) -> Dict[str, Any]:
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    request_id = payload.get("request_id")
    entity_id = payload.get("entity_id")
    metric = payload.get("metric")
    observations = payload.get("observations")
    steps = payload.get("forecast_steps")
    declared_use = payload.get("declared_use")

    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be a non-empty string")
    if not isinstance(entity_id, str) or not entity_id.strip():
        raise ValueError("entity_id must be a non-empty string")
    if not isinstance(metric, str) or not metric.strip():
        raise ValueError("metric must be a non-empty string")
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= MAX_FORECAST_STEPS:
        raise ValueError("forecast_steps must be an integer from 1 to 24")
    if declared_use not in {"informational", "planning", "operational_support", "safety_critical"}:
        raise ValueError("declared_use must be a supported use category")
    if not isinstance(observations, list) or not observations:
        raise ValueError("observations must be a non-empty list")

    seen_ids, seen_times = set(), set()
    parsed: List[Dict[str, Any]] = []
    findings: List[Dict[str, str]] = []
    for index, item in enumerate(observations):
        if not isinstance(item, Mapping):
            raise ValueError(f"observation at index {index} must be an object")
        oid = item.get("observation_id")
        source = item.get("source_reference")
        if not isinstance(oid, str) or not oid.strip():
            raise ValueError(f"observation at index {index} has no valid observation_id")
        if oid in seen_ids:
            raise ValueError(f"duplicate observation_id: {oid}")
        seen_ids.add(oid)
        if not isinstance(source, str) or not source.strip():
            raise ValueError(f"observation '{oid}' requires source_reference")
        value = item.get("value")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise ValueError(f"observation '{oid}' value must be a finite number")
        timestamp = _parse_time(item.get("timestamp"), oid)
        instant = timestamp.timestamp()
        if instant in seen_times:
            raise ValueError("duplicate observation timestamps are not allowed")
        seen_times.add(instant)
        parsed.append({
            "observation_id": oid,
            "timestamp": timestamp.isoformat(),
            "value": float(value),
            "source_reference": source,
            "quality_status": item.get("quality_status", "unknown"),
            "_instant": instant,
        })

    parsed.sort(key=lambda row: (row["_instant"], row["observation_id"]))
    for row in parsed:
        row.pop("_instant")

    safety_critical = declared_use == "safety_critical"
    if safety_critical:
        findings.append({
            "code": "SAFETY_CRITICAL_FORECAST_BLOCKED",
            "severity": "error",
            "message": "Forecast generation is blocked for safety-critical declared use.",
        })
        return {
            "request_id": request_id, "skill_id": SKILL_ID, "skill_version": SKILL_VERSION,
            "status": "blocked", "forecast_available": False,
            "observation_count": len(parsed), "observations": parsed, "observed_range": None, "diagnostics": None,
            "forecast": [], "findings": findings, "human_review_required": True,
            "model_status": "exploratory_unvalidated_ols_baseline",
            "uncertainty_statement": "No forecast generated. This Skill has no authority for safety-critical decisions.",
            "limitations": list(LIMITATIONS),
        }

    if len(parsed) < MIN_OBSERVATIONS:
        findings.append({
            "code": "INSUFFICIENT_OBSERVATIONS",
            "severity": "warning",
            "message": f"At least {MIN_OBSERVATIONS} observations are required; no forecast was generated.",
        })
        return {
            "request_id": request_id, "skill_id": SKILL_ID, "skill_version": SKILL_VERSION,
            "status": "insufficient_data", "forecast_available": False,
            "observation_count": len(parsed), "observations": parsed,
            "observed_range": {"minimum": min(r["value"] for r in parsed),
                               "maximum": max(r["value"] for r in parsed)},
            "diagnostics": None, "forecast": [], "findings": findings,
            "human_review_required": True,
            "model_status": "exploratory_unvalidated_ols_baseline",
            "uncertainty_statement": "Insufficient observations; no forecast is available.",
            "limitations": list(LIMITATIONS),
        }

    values = [row["value"] for row in parsed]
    n = len(values)
    x_mean = (n - 1) / 2.0
    y_mean = sum(values) / n
    denominator = sum((x - x_mean) ** 2 for x in range(n))
    slope = sum((x - x_mean) * (value - y_mean) for x, value in enumerate(values)) / denominator
    intercept = y_mean - slope * x_mean
    fitted = [intercept + slope * x for x in range(n)]
    mae = sum(abs(actual - estimate) for actual, estimate in zip(values, fitted)) / n
    forecasts = [
        {"step": step, "value": intercept + slope * (n - 1 + step),
         "basis": "linear_extrapolation_by_observation_index"}
        for step in range(1, steps + 1)
    ]
    findings.append({
        "code": "EXPLORATORY_UNVALIDATED_PROJECTION",
        "severity": "warning",
        "message": "Projection is an unvalidated linear extrapolation; do not treat it as a guaranteed outcome.",
    })
    findings.append({
        "code": "IN_SAMPLE_MAE_ONLY",
        "severity": "info",
        "message": "Reported MAE is calculated on fitting observations and is not a calibrated future uncertainty interval.",
    })

    return {
        "request_id": request_id, "skill_id": SKILL_ID, "skill_version": SKILL_VERSION,
        "status": "needs_review", "forecast_available": True,
        "observation_count": n, "observations": parsed,
        "observed_range": {"minimum": min(values), "maximum": max(values)},
        "diagnostics": {
            "method": "ordinary_least_squares_on_observation_index",
            "slope_per_observation": slope,
            "intercept": intercept,
            "in_sample_mean_absolute_error": mae,
            "fit_sample_count": n,
        },
        "forecast": forecasts, "findings": findings,
        "human_review_required": True,
        "model_status": "exploratory_unvalidated_ols_baseline",
        "uncertainty_statement": "No calibrated prediction interval is provided. In-sample MAE is descriptive only; extrapolation uncertainty is not quantified.",
        "limitations": list(LIMITATIONS),
    }
