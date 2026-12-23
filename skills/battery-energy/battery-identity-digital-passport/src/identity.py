"""Deterministic, read-only reference logic for AXIS Battery Identity Skill.

This module validates a narrow metadata contract. It does not authenticate
manufacturer identifiers, prove ownership/title, or query any registry.
"""
from __future__ import annotations

from datetime import datetime
from hashlib import sha256
import re
from typing import Any


SKILL_ID = "axis.battery.identity-digital-passport"
SKILL_VERSION = "0.1.0"
SUPPORTED_CONTEXTS = {
    "road_vehicle", "micromobility", "heavy_equipment",
    "stationary_storage", "critical_power", "service_testing",
}
SUPPORTED_ASSET_TYPES = {"battery", "battery_pack", "battery_module", "battery_system"}
SUPPORTED_IDENTIFIER_TYPES = {
    "manufacturer_serial", "manufacturer_part_number", "oem_asset_id",
    "fleet_asset_id", "service_label", "other",
}
SUPPORTED_SOURCE_TYPES = {
    "manufacturer_document", "asset_label_observation",
    "authorised_system_export", "user_declaration", "other",
}
LIMITATIONS = [
    "Metadata validation is not authentication of the underlying identifier or source.",
    "The result does not prove legal ownership, title, uniqueness, custody, condition or safety.",
    "No live OEM, BMS, asset registry, database or external service is queried.",
    "The AXIS reference is provisional and namespace-scoped, not a globally authoritative identity.",
]


class InputError(ValueError):
    """Raised when the supplied identity payload violates the reference contract."""


def _required_text(value: Any, field: str, maximum: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise InputError(f"{field} must be a non-empty string of at most {maximum} characters")
    return value


def _valid_datetime(value: str, field: str) -> None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise InputError(f"{field} must be an ISO-8601 date-time") from exc
    if parsed.tzinfo is None:
        raise InputError(f"{field} must include a timezone offset")


def validate_input(payload: dict[str, Any]) -> None:
    if not isinstance(payload, dict):
        raise InputError("payload must be an object")
    allowed = {
        "request_id", "tenant_namespace", "application_context", "asset_type",
        "manufacturer", "model", "chemistry", "configuration", "identifiers",
        "lifecycle_reference",
    }
    unknown = set(payload) - allowed
    if unknown:
        raise InputError(f"unknown fields: {', '.join(sorted(unknown))}")
    _required_text(payload.get("request_id"), "request_id", 128)
    if payload.get("application_context") not in SUPPORTED_CONTEXTS:
        raise InputError("unsupported application_context")
    if payload.get("asset_type") not in SUPPORTED_ASSET_TYPES:
        raise InputError("unsupported asset_type")
    namespace = payload.get("tenant_namespace")
    if namespace is not None:
        _required_text(namespace, "tenant_namespace", 128)
    identifiers = payload.get("identifiers")
    if not isinstance(identifiers, list) or not 1 <= len(identifiers) <= 20:
        raise InputError("identifiers must contain between 1 and 20 entries")
    for index, identifier in enumerate(identifiers):
        if not isinstance(identifier, dict):
            raise InputError(f"identifiers[{index}] must be an object")
        required = {"identifier_type", "value", "source_type", "source_reference", "captured_at"}
        if set(identifier) != required:
            raise InputError(f"identifiers[{index}] must contain exactly {sorted(required)}")
        if identifier["identifier_type"] not in SUPPORTED_IDENTIFIER_TYPES:
            raise InputError(f"identifiers[{index}].identifier_type is unsupported")
        _required_text(identifier["value"], f"identifiers[{index}].value", 256)
        if identifier["source_type"] not in SUPPORTED_SOURCE_TYPES:
            raise InputError(f"identifiers[{index}].source_type is unsupported")
        _required_text(identifier["source_reference"], f"identifiers[{index}].source_reference", 512)
        _valid_datetime(_required_text(identifier["captured_at"], f"identifiers[{index}].captured_at", 64), f"identifiers[{index}].captured_at")


def _axis_reference(namespace: str, asset_type: str, identifiers: list[dict[str, str]]) -> str:
    # Stable canonical ordering; raw identifier values are not exposed in the AXIS reference.
    canonical = "|".join(
        f"{item['identifier_type']}:{item['value'].strip()}"
        for item in sorted(identifiers, key=lambda x: (x["identifier_type"], x["value"].strip()))
    )
    digest = sha256(f"{namespace}|{asset_type}|{canonical}".encode("utf-8")).hexdigest()[:24]
    return f"axisbat_{digest}"


def assess_identity(payload: dict[str, Any]) -> dict[str, Any]:
    """Return a provisional identity record; no persistence or external lookup occurs."""
    validate_input(payload)
    namespace = payload.get("tenant_namespace")
    reference = (
        _axis_reference(namespace, payload["asset_type"], payload["identifiers"])
        if namespace else None
    )
    duplicate_values = len({
        (item["identifier_type"], item["value"].strip())
        for item in payload["identifiers"]
    }) != len(payload["identifiers"])
    warnings = [
        "Declared identifiers and their sources are submitter-supplied and have not been authenticated.",
        "No registry lookup was performed; uniqueness across AXIS or external systems is unknown.",
    ]
    if duplicate_values:
        warnings.append("Duplicate identifier type/value pairs occur within this request.")
    if not namespace:
        warnings.append("No tenant namespace was supplied; an AXIS asset reference was not generated.")
    findings = [
        f"Accepted {len(payload['identifiers'])} declared identifier record(s) for metadata structuring.",
        f"Application context: {payload['application_context']}.",
        "Identity remains provisional pending authorised human review.",
    ]
    return {
        "request_id": payload["request_id"],
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "status": "completed",
        "identity_state": "provisional" if reference else "pending_namespace",
        "axis_asset_reference": reference,
        "asset_type": payload["asset_type"],
        "identifiers": [dict(item) for item in payload["identifiers"]],
        "findings": findings,
        "warnings": warnings,
        "human_review_required": True,
        "limitations": list(LIMITATIONS),
    }
