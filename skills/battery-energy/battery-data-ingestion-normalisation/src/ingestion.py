"""Deterministic read-only battery observation normalisation reference."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

SKILL_ID = "axis.battery.data-ingestion-normalisation"
SKILL_VERSION = "0.1.0"
CONTEXTS = {"road_vehicle", "micromobility", "heavy_equipment", "stationary_storage", "critical_power", "service_testing"}
SOURCE_TYPES = {"authorised_system_export", "bms_export", "test_instrument_export", "user_supplied", "other"}
LIMITATIONS = [
    "Only structured caller-supplied JSON observations are supported; no vendor file, CAN or proprietary BMS parser is included.",
    "Only explicitly supported parameter and unit pairs are converted; unsupported pairs are preserved and flagged.",
    "Normalisation does not establish source authenticity, sensor calibration, measurement accuracy or data completeness.",
    "No battery safety, condition, compatibility, operating-limit or regulatory assessment is performed.",
    "No persistence, network, registry, OEM/BMS integration or device control is performed.",
]

# Each conversion is (canonical unit, multiplier, additive offset): canonical = value * multiplier + offset.
CONVERSIONS = {
    ("voltage", "V"): ("V", Decimal("1"), Decimal("0")),
    ("voltage", "mV"): ("V", Decimal("0.001"), Decimal("0")),
    ("current", "A"): ("A", Decimal("1"), Decimal("0")),
    ("current", "mA"): ("A", Decimal("0.001"), Decimal("0")),
    ("temperature", "°C"): ("°C", Decimal("1"), Decimal("0")),
    ("temperature", "C"): ("°C", Decimal("1"), Decimal("0")),
    ("temperature", "°F"): ("°C", Decimal(5) / Decimal(9), Decimal(-32) * Decimal(5) / Decimal(9)),
    ("temperature", "F"): ("°C", Decimal(5) / Decimal(9), Decimal(-32) * Decimal(5) / Decimal(9)),
    ("temperature", "K"): ("°C", Decimal("1"), Decimal("-273.15")),
    ("energy", "Wh"): ("Wh", Decimal("1"), Decimal("0")),
    ("energy", "kWh"): ("Wh", Decimal("1000"), Decimal("0")),
    ("capacity", "Ah"): ("Ah", Decimal("1"), Decimal("0")),
    ("capacity", "mAh"): ("Ah", Decimal("0.001"), Decimal("0")),
    ("power", "W"): ("W", Decimal("1"), Decimal("0")),
    ("power", "kW"): ("W", Decimal("1000"), Decimal("0")),
    ("state_of_charge", "%"): ("%", Decimal("1"), Decimal("0")),
    ("state_of_charge", "fraction"): ("%", Decimal("100"), Decimal("0")),
}

class InputError(ValueError):
    """Input violates the declared ingestion contract."""


def _text(value: Any, field: str, limit: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise InputError(f"{field} must be a non-empty string of at most {limit} characters")
    return value


def _timestamp(value: Any, field: str) -> tuple[str, str]:
    raw = _text(value, field, 64)
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InputError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise InputError(f"{field} must include a timezone offset")
    utc = parsed.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
    return raw, utc


def _decimal(value: Any, field: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise InputError(f"{field} must be a finite numeric value")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise InputError(f"{field} must be a finite numeric value") from exc
    if not result.is_finite():
        raise InputError(f"{field} must be finite")
    return result


def validate_payload(payload: dict[str, Any]) -> None:
    if not isinstance(payload, dict):
        raise InputError("payload must be an object")
    allowed = {"request_id", "application_context", "asset_reference", "source", "observations"}
    if set(payload) != allowed:
        raise InputError(f"payload must contain exactly {sorted(allowed)}")
    _text(payload["request_id"], "request_id", 128)
    if payload["application_context"] not in CONTEXTS:
        raise InputError("unsupported application_context")
    _text(payload["asset_reference"], "asset_reference", 128)
    source = payload["source"]
    if not isinstance(source, dict) or set(source) - {"source_type", "source_reference", "captured_at", "source_version"}:
        raise InputError("source has invalid shape")
    required = {"source_type", "source_reference", "captured_at"}
    if not required.issubset(source):
        raise InputError("source is missing required fields")
    if source["source_type"] not in SOURCE_TYPES:
        raise InputError("unsupported source_type")
    _text(source["source_reference"], "source.source_reference", 512)
    _timestamp(source["captured_at"], "source.captured_at")
    if source.get("source_version") is not None:
        _text(source["source_version"], "source.source_version", 128)
    observations = payload["observations"]
    if not isinstance(observations, list) or not 1 <= len(observations) <= 10000:
        raise InputError("observations must contain between 1 and 10000 entries")
    for index, item in enumerate(observations):
        if not isinstance(item, dict):
            raise InputError(f"observations[{index}] must be an object")
        allowed_item = {"parameter", "value", "unit", "observed_at", "sensor_reference", "quality_code"}
        if set(item) - allowed_item or not {"parameter", "value", "unit", "observed_at"}.issubset(item):
            raise InputError(f"observations[{index}] has invalid shape")
        _text(item["parameter"], f"observations[{index}].parameter", 80)
        _decimal(item["value"], f"observations[{index}].value")
        _text(item["unit"], f"observations[{index}].unit", 32)
        _timestamp(item["observed_at"], f"observations[{index}].observed_at")
        for optional in ("sensor_reference", "quality_code"):
            if item.get(optional) is not None:
                _text(item[optional], f"observations[{index}].{optional}", 128 if optional == "sensor_reference" else 80)


def normalise_payload(payload: dict[str, Any]) -> dict[str, Any]:
    validate_payload(payload)
    output_observations = []
    warnings: list[str] = []
    seen: set[tuple[str, str, str, str]] = set()
    duplicate_count = 0
    normalised_count = 0
    unsupported_count = 0

    for index, item in enumerate(payload["observations"]):
        value = _decimal(item["value"], f"observations[{index}].value")
        parameter = item["parameter"].strip().lower()
        unit = item["unit"].strip()
        raw_timestamp, utc_timestamp = _timestamp(item["observed_at"], f"observations[{index}].observed_at")
        key = (parameter, str(value), unit, raw_timestamp)
        duplicate = key in seen
        if duplicate:
            duplicate_count += 1
        seen.add(key)

        conversion = CONVERSIONS.get((parameter, unit))
        if conversion is None:
            unsupported_count += 1
            warnings.append(f"Observation {index} has unsupported parameter/unit pair {parameter!r}/{unit!r}; source value preserved without conversion.")
            canonical_value = None
            canonical_unit = None
            status = "unsupported"
        else:
            canonical_unit, multiplier, offset = conversion
            canonical_value = format(value * multiplier + offset, "f")
            status = "normalised"
            normalised_count += 1

        output_observations.append({
            "index": index,
            "parameter": parameter,
            "source_value": str(value),
            "source_unit": unit,
            "canonical_value": canonical_value,
            "canonical_unit": canonical_unit,
            "source_timestamp": raw_timestamp,
            "observed_at_utc": utc_timestamp,
            "sensor_reference": item.get("sensor_reference"),
            "quality_code": item.get("quality_code"),
            "source_reference": payload["source"]["source_reference"],
            "status": status,
            "duplicate_in_request": duplicate,
        })

    if unsupported_count:
        warnings.append(f"{unsupported_count} observation(s) were preserved but not converted.")
    if duplicate_count:
        warnings.append(f"{duplicate_count} duplicate observation(s) were preserved; no records were removed.")
    return {
        "request_id": payload["request_id"],
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "status": "completed",
        "asset_reference": payload["asset_reference"],
        "source": {
            **payload["source"],
            "captured_at_utc": _timestamp(payload["source"]["captured_at"], "source.captured_at")[1],
        },
        "observations": output_observations,
        "summary": {
            "received": len(output_observations),
            "normalised": normalised_count,
            "unsupported": unsupported_count,
            "preserved_duplicates": duplicate_count,
        },
        "warnings": warnings,
        "limitations": list(LIMITATIONS),
    }
