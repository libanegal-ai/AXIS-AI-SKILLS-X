"""Deterministic, read-only contextual assessment of supplied SOC/SOH/SOP records."""
from datetime import datetime, timezone

METRICS = {"SOC": "%", "SOH": "%", "SOP": None}
LIMITATIONS = [
    "Values are supplied estimates, not independently measured or verified by AXIS.",
    "SOC, SOH and SOP are distinct metrics and are not interchangeable.",
    "No chemistry-independent or application-independent threshold is applied.",
    "No safety, fitness-for-service, warranty, compliance or release decision is made.",
    "Human/domain-expert review is required before consequential use."
]

def _parse_time(value):
    if not isinstance(value, str):
        raise ValueError("timestamp_required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("timestamp_must_be_iso8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp_timezone_required")
    return parsed.astimezone(timezone.utc)

def evaluate_condition(payload):
    """Validate supplied indicator records without deriving missing battery metrics."""
    if not isinstance(payload, dict):
        raise ValueError("payload_must_be_object")
    if set(payload) - {"assessment_id", "assessed_at", "battery_context", "indicators"}:
        raise ValueError("unknown_top_level_fields")
    assessment_id = payload.get("assessment_id")
    context = payload.get("battery_context")
    indicators = payload.get("indicators")
    if not isinstance(assessment_id, str) or not assessment_id.strip():
        raise ValueError("assessment_id_required")
    if not isinstance(context, dict) or not context.get("chemistry") or not context.get("application"):
        raise ValueError("chemistry_and_application_required")
    if not isinstance(indicators, list):
        raise ValueError("indicators_must_be_list")
    assessed_at = _parse_time(payload["assessed_at"]) if payload.get("assessed_at") else None
    seen = set()
    results = []
    review = False
    for item in indicators:
        if not isinstance(item, dict):
            raise ValueError("indicator_must_be_object")
        allowed = {"metric", "value", "unit", "method", "observed_at", "source", "uncertainty", "reference_id"}
        if set(item) - allowed:
            raise ValueError("unknown_indicator_fields")
        metric = item.get("metric")
        if metric not in METRICS:
            raise ValueError("unsupported_metric")
        for field in ("value", "unit", "method", "observed_at", "source"):
            if field not in item or item[field] is None or item[field] == "":
                raise ValueError(f"{field}_required")
        value = item["value"]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("indicator_value_must_be_numeric")
        if metric in ("SOC", "SOH") and item["unit"] != "%":
            raise ValueError(f"{metric}_unit_must_be_percent")
        if metric == "SOC" and not 0 <= value <= 100:
            raise ValueError("soc_outside_percentage_representation")
        if metric == "SOH" and not 0 <= value <= 100:
            raise ValueError("soh_outside_percentage_representation")
        if metric == "SOP" and item["unit"].strip() == "":
            raise ValueError("sop_unit_required")
        observed = _parse_time(item["observed_at"])
        if assessed_at and observed > assessed_at:
            status = "review_required"
            reasons = ["observation_after_assessment_time"]
            review = True
        else:
            status = "contextual_value_recorded"
            reasons = []
        key = (metric, observed.isoformat(), item["source"])
        if key in seen:
            status = "review_required"
            reasons.append("duplicate_metric_timestamp_source_record")
            review = True
        seen.add(key)
        uncertainty = item.get("uncertainty")
        if uncertainty is not None and (isinstance(uncertainty, bool) or not isinstance(uncertainty, (int, float)) or uncertainty < 0):
            raise ValueError("uncertainty_must_be_nonnegative_number")
        results.append({
            "metric": metric, "value": value, "unit": item["unit"],
            "method": item["method"], "observed_at_utc": observed.isoformat().replace("+00:00", "Z"),
            "source": item["source"], "uncertainty": uncertainty,
            "reference_id": item.get("reference_id"), "status": status, "review_reasons": reasons
        })
    present = {record["metric"] for record in results}
    missing = sorted(set(METRICS) - present)
    if not results:
        overall = "insufficient_evidence"
    elif review or missing:
        overall = "review_required" if results else "insufficient_evidence"
    else:
        overall = "contextual_indicators_available"
    return {
        "assessment_id": assessment_id,
        "context": dict(context),
        "indicators": results,
        "missing_metrics": missing,
        "overall_status": overall,
        "verification_state": "not_verified",
        "human_review_required": True,
        "limitations": LIMITATIONS.copy()
    }
