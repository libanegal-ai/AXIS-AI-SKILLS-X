"""Deterministic, read-only battery data quality and evidence assessment."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

SKILL_ID = "axis.battery.data-quality-evidence-assessment"
SKILL_VERSION = "0.1.0"
LIMITATIONS = [
    "Findings describe supplied data structure and declared metadata; they do not authenticate the source or prove measurement truth.",
    "Sensor calibration, instrument traceability, physical plausibility and data completeness beyond supplied fields are not independently verified.",
    "Freshness and future-time findings are evaluated only against explicit caller-supplied policy; no universal threshold is embedded.",
    "No battery safety, condition, SOC/SOH, fault, compatibility, regulatory or operating-limit assessment is performed.",
    "No persistence, network, external service, BMS integration or device control is performed.",
]


class InputError(ValueError):
    """Input violates the quality assessment contract."""


def _text(value: Any, field: str, limit: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise InputError(f"{field} must be a non-empty string of at most {limit} characters")
    return value


def _time(value: Any, field: str) -> datetime:
    raw = _text(value, field, 64)
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InputError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise InputError(f"{field} must include a timezone offset")
    return parsed.astimezone(timezone.utc)


def _number(value: Any, field: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise InputError(f"{field} must be numeric")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise InputError(f"{field} must be numeric") from exc
    if not result.is_finite():
        raise InputError(f"{field} must be finite")
    return result


def validate_payload(payload: dict[str, Any]) -> None:
    if not isinstance(payload, dict):
        raise InputError("payload must be an object")
    allowed = {"request_id", "asset_reference", "source", "observations", "assessment_at", "policy"}
    if set(payload) - allowed or not {"request_id", "asset_reference", "source", "observations", "assessment_at"}.issubset(payload):
        raise InputError("payload has missing or unknown fields")
    _text(payload["request_id"], "request_id", 128)
    _text(payload["asset_reference"], "asset_reference", 128)
    _time(payload["assessment_at"], "assessment_at")
    source = payload["source"]
    if not isinstance(source, dict) or set(source) - {"source_type", "source_reference", "captured_at", "source_version"}:
        raise InputError("source has invalid shape")
    if not {"source_type", "source_reference", "captured_at"}.issubset(source):
        raise InputError("source is missing required provenance fields")
    _text(source["source_type"], "source.source_type", 80)
    _text(source["source_reference"], "source.source_reference", 512)
    _time(source["captured_at"], "source.captured_at")
    if source.get("source_version") is not None:
        _text(source["source_version"], "source.source_version", 128)
    observations = payload["observations"]
    if not isinstance(observations, list) or not 1 <= len(observations) <= 10000:
        raise InputError("observations must contain between 1 and 10000 entries")
    required = {"index", "parameter", "source_value", "source_unit", "source_timestamp", "observed_at_utc", "source_reference", "status"}
    allowed_obs = required | {"canonical_value", "canonical_unit", "sensor_reference", "quality_code", "duplicate_in_request"}
    for i, item in enumerate(observations):
        if not isinstance(item, dict) or not required.issubset(item) or set(item) - allowed_obs:
            raise InputError(f"observations[{i}] has invalid shape")
        if isinstance(item["index"], bool) or not isinstance(item["index"], int) or item["index"] < 0:
            raise InputError(f"observations[{i}].index must be a non-negative integer")
        for field, limit in (("parameter", 80), ("source_value", 128), ("source_unit", 32), ("source_reference", 512)):
            _text(item[field], f"observations[{i}].{field}", limit)
        _number(item["source_value"], f"observations[{i}].source_value")
        _time(item["source_timestamp"], f"observations[{i}].source_timestamp")
        _time(item["observed_at_utc"], f"observations[{i}].observed_at_utc")
        if item["status"] not in {"normalised", "unsupported"}:
            raise InputError(f"observations[{i}].status is invalid")
        if item.get("canonical_value") is not None:
            _number(item["canonical_value"], f"observations[{i}].canonical_value")
        if item.get("sensor_reference") is not None:
            _text(item["sensor_reference"], f"observations[{i}].sensor_reference", 128)
        if item.get("quality_code") is not None:
            _text(item["quality_code"], f"observations[{i}].quality_code", 80)
        if item.get("duplicate_in_request") is not None and not isinstance(item["duplicate_in_request"], bool):
            raise InputError(f"observations[{i}].duplicate_in_request must be boolean")
    policy = payload.get("policy", {})
    if not isinstance(policy, dict) or set(policy) - {"max_age_seconds", "max_future_skew_seconds", "minimum_completeness_percent", "require_sensor_reference", "require_quality_code"}:
        raise InputError("policy has invalid shape")
    for key in ("max_age_seconds", "max_future_skew_seconds"):
        if key in policy and (isinstance(policy[key], bool) or not isinstance(policy[key], int) or policy[key] < 0):
            raise InputError(f"policy.{key} must be a non-negative integer")
    if "minimum_completeness_percent" in policy:
        value = _number(policy["minimum_completeness_percent"], "policy.minimum_completeness_percent")
        if not Decimal("0") <= value <= Decimal("100"):
            raise InputError("policy.minimum_completeness_percent must be between 0 and 100")
    for key in ("require_sensor_reference", "require_quality_code"):
        if key in policy and not isinstance(policy[key], bool):
            raise InputError(f"policy.{key} must be boolean")


def assess_quality(payload: dict[str, Any]) -> dict[str, Any]:
    validate_payload(payload)
    now = _time(payload["assessment_at"], "assessment_at")
    policy = payload.get("policy", {})
    source = payload["source"]
    findings: list[dict[str, Any]] = []
    evidence: list[dict[str, Any]] = []
    observations = payload["observations"]
    source_type = source["source_type"]
    source_captured_at = _time(source["captured_at"], "source.captured_at")
    if source_captured_at > now:
        findings.append({"code": "SOURCE_CAPTURE_AFTER_ASSESSMENT", "severity": "warning", "message": "Source capture timestamp is later than the declared assessment timestamp."})

    if source_type == "other":
        findings.append({"code": "SOURCE_TYPE_UNSPECIFIED", "severity": "warning", "message": "Source type is generic and requires human clarification."})
    if not source["source_reference"].strip():
        findings.append({"code": "SOURCE_REFERENCE_MISSING", "severity": "critical", "message": "Source reference is missing."})

    signatures: dict[tuple[str, str], set[tuple[str, str]]] = {}
    seen_exact: set[tuple[str, str, str, str, str]] = set()
    duplicate_count = 0
    conflict_count = 0
    unsupported_count = 0
    sensor_count = 0
    quality_code_count = 0
    stale_count = 0
    future_count = 0
    valid_timestamp_count = 0
    provenance_matches = 0

    for pos, item in enumerate(observations):
        obs_time = _time(item["observed_at_utc"], f"observations[{pos}].observed_at_utc")
        source_time = _time(item["source_timestamp"], f"observations[{pos}].source_timestamp")
        if abs((source_time - obs_time).total_seconds()) > 1:
            findings.append({"code": "TIMESTAMP_NORMALISATION_MISMATCH", "severity": "warning", "observation_index": item["index"], "message": "Source timestamp and UTC-normalised timestamp do not represent the same instant within one second."})
        valid_timestamp_count += 1
        parameter = item["parameter"].strip().lower()
        value = item["source_value"].strip()
        unit = item["source_unit"].strip()
        exact_key = (parameter, value, unit, item["source_timestamp"], item["source_reference"])
        exact_duplicate = exact_key in seen_exact
        seen_exact.add(exact_key)
        if exact_duplicate:
            duplicate_count += 1
            findings.append({"code": "EXACT_DUPLICATE", "severity": "warning", "observation_index": item["index"], "message": "An exact repeated observation was detected; records are retained."})

        conflict_key = (parameter, item["observed_at_utc"])
        signatures.setdefault(conflict_key, set()).add((value, unit))
        if item.get("sensor_reference"):
            sensor_count += 1
        if item.get("quality_code"):
            quality_code_count += 1
        if item["source_reference"] == source["source_reference"]:
            provenance_matches += 1
        else:
            findings.append({"code": "SOURCE_REFERENCE_MISMATCH", "severity": "warning", "observation_index": item["index"], "message": "Observation source reference differs from the payload-level source reference."})
        if item["status"] == "unsupported":
            unsupported_count += 1
            findings.append({"code": "UNSUPPORTED_NORMALISATION", "severity": "warning", "observation_index": item["index"], "message": "Observation has no declared canonical conversion; original value and unit remain the basis."})

        age = (now - obs_time).total_seconds()
        if age < -policy.get("max_future_skew_seconds", 0):
            future_count += 1
            findings.append({"code": "FUTURE_TIMESTAMP", "severity": "warning", "observation_index": item["index"], "message": "Observation timestamp exceeds the caller's permitted future skew."})
        if "max_age_seconds" in policy and age > policy["max_age_seconds"]:
            stale_count += 1
            findings.append({"code": "STALE_BY_POLICY", "severity": "warning", "observation_index": item["index"], "message": "Observation is older than the caller-defined maximum age."})

        evidence.append({
            "evidence_id": f"obs-{item['index']}",
            "observation_index": item["index"],
            "source_reference": item["source_reference"],
            "source_timestamp": item["source_timestamp"],
            "observed_at_utc": item["observed_at_utc"],
            "checks": {
                "timestamp_parseable": True,
                "source_reference_matches": item["source_reference"] == source["source_reference"],
                "normalisation_supported": item["status"] == "normalised",
                "sensor_reference_present": bool(item.get("sensor_reference")),
                "quality_code_present": bool(item.get("quality_code")),
                "exact_duplicate": exact_duplicate
            }
        })

    for (parameter, timestamp), values in signatures.items():
        if len(values) > 1:
            conflict_count += 1
            findings.append({"code": "CONFLICTING_OBSERVATIONS", "severity": "warning", "parameter": parameter, "observed_at_utc": timestamp, "message": "Different source values or units exist for the same parameter and timestamp; no winner is selected."})

    total = len(observations)
    # Include optional metadata so coverage is not guaranteed by required fields alone.
    completeness_fields = ["parameter", "source_value", "source_unit", "source_timestamp", "observed_at_utc", "source_reference", "sensor_reference", "quality_code"]
    present = sum(1 for item in observations for field in completeness_fields if item.get(field) not in (None, ""))
    completeness = round((present / (total * len(completeness_fields))) * 100, 2)
    if policy.get("require_sensor_reference") and sensor_count < total:
        findings.append({"code": "SENSOR_REFERENCE_GAP", "severity": "warning", "message": "One or more observations lack a sensor reference under the supplied policy."})
    if policy.get("require_quality_code") and quality_code_count < total:
        findings.append({"code": "QUALITY_CODE_GAP", "severity": "warning", "message": "One or more observations lack a quality code under the supplied policy."})
    if "minimum_completeness_percent" in policy and completeness < float(policy["minimum_completeness_percent"]):
        findings.append({"code": "COMPLETENESS_BELOW_POLICY", "severity": "warning", "message": "Completeness is below the caller-defined minimum."})

    if unsupported_count or conflict_count or duplicate_count or stale_count or future_count or findings:
        assessment_status = "review_required"
    else:
        assessment_status = "descriptive_checks_passed"
    if source_type == "other" or not source.get("source_reference"):
        assessment_status = "insufficient_evidence"

    return {
        "request_id": payload["request_id"],
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "status": "completed",
        "asset_reference": payload["asset_reference"],
        "assessment": {
            "status": assessment_status,
            "assessment_at": payload["assessment_at"],
            "observation_count": total,
            "completeness_percent": completeness,
            "source_type": source_type,
            "source_reference": source["source_reference"],
            "source_capture_timestamp": source["captured_at"],
            "metrics": {
                "valid_timestamps": valid_timestamp_count,
                "timestamp_normalisation_mismatches": sum(1 for f in findings if f["code"] == "TIMESTAMP_NORMALISATION_MISMATCH"),
                "source_capture_after_assessment": source_captured_at > now,
                "source_reference_matches": provenance_matches,
                "exact_duplicates": duplicate_count,
                "conflict_groups": conflict_count,
                "unsupported_observations": unsupported_count,
                "observations_stale_by_policy": stale_count,
                "observations_future_by_policy": future_count,
                "sensor_references_present": sensor_count,
                "quality_codes_present": quality_code_count
            },
            "policy_applied": dict(policy),
            "human_review_required": True,
            "verification_state": "not_verified"
        },
        "findings": findings,
        "evidence": evidence,
        "limitations": list(LIMITATIONS)
    }
