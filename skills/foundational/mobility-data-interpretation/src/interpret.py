"""FND-001 deterministic, read-only mobility record interpretation.

Standard-library only. No network, filesystem, model, or persistence access.
This function is not a JSON Schema validator; validate at the runtime boundary.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping


SKILL_ID = "axis.foundational.mobility-data-interpretation"
SKILL_VERSION = "0.1.0"
LIMITATIONS = [
    "Source declarations are not independently authenticated or verified.",
    "No domain-specific engineering, safety or regulatory determination is performed.",
    "Unknown units are not inferred and measurements are not converted.",
    "Model-assisted semantic interpretation is not implemented.",
]


def _parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            return None
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        return None


def interpret(payload: Mapping[str, Any]) -> Dict[str, Any]:
    """Interpret a validated request mapping and return a deterministic envelope.

    Defensive checks reject malformed top-level data. Full contract validation,
    tenant authorization and output-schema validation belong to the host runtime.
    """
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")

    request_id = payload.get("request_id")
    domain = payload.get("domain")
    records = payload.get("records")
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be a non-empty string")
    if not isinstance(domain, str) or not domain:
        raise ValueError("domain must be a non-empty string")
    if not isinstance(records, list) or not records:
        raise ValueError("records must be a non-empty list")

    findings: List[Dict[str, Any]] = []
    output_records: List[Dict[str, Any]] = []
    seen_ids: set[str] = set()
    values_by_field: Dict[tuple[str, str], List[tuple[Any, str]]] = {}

    reference_time = _parse_time(payload.get("reference_time"))
    stale_after = payload.get("stale_after_seconds")
    if not isinstance(stale_after, int) or isinstance(stale_after, bool) or stale_after <= 0:
        stale_after = None

    def add(code: str, severity: str, message: str, record_ids: List[str],
            refs: List[str], kind: str = "observation") -> None:
        findings.append({
            "code": code,
            "severity": severity,
            "message": message,
            "record_ids": sorted(set(record_ids)),
            "evidence_references": sorted(set(refs)),
            "kind": kind,
        })

    for index, record in enumerate(records):
        if not isinstance(record, Mapping):
            add("INVALID_RECORD", "error", f"Record at index {index} is not an object.", [], [])
            continue

        record_id = record.get("record_id")
        if not isinstance(record_id, str) or not record_id:
            add("INVALID_RECORD_ID", "error", f"Record at index {index} has no valid record_id.", [], [])
            continue

        source = record.get("source")
        if not isinstance(source, Mapping):
            source = {}
        source_type = source.get("source_type")
        source_ref = source.get("source_reference")
        if not isinstance(source_type, str) or not source_type:
            source_type = "unknown"
            add("MISSING_SOURCE_TYPE", "warning", "Source type is missing or invalid.", [record_id], [])
        if not isinstance(source_ref, str) or not source_ref:
            source_ref = "unprovided"
            add("MISSING_SOURCE_REFERENCE", "warning", "Source reference is missing.", [record_id], [])

        if record_id in seen_ids:
            add("DUPLICATE_RECORD_ID", "error", "Record identifier occurs more than once.", [record_id], [source_ref])
        seen_ids.add(record_id)

        observed_raw = record.get("observed_at")
        observed = _parse_time(observed_raw)
        if observed_raw is None:
            add("MISSING_OBSERVED_AT", "warning", "Observation timestamp is absent.", [record_id], [source_ref])
        elif observed is None:
            add("INVALID_TIMESTAMP", "warning", "Observation timestamp is invalid or lacks a timezone.", [record_id], [source_ref])
        elif reference_time is not None and stale_after is not None:
            age = (reference_time - observed).total_seconds()
            if age > stale_after:
                add("STALE_RECORD", "warning", "Record is older than the caller-supplied freshness window.", [record_id], [source_ref])

        fields = record.get("fields")
        if not isinstance(fields, Mapping):
            fields = {}
            add("INVALID_FIELDS", "error", "Record fields must be an object.", [record_id], [source_ref])

        safe_fields: Dict[str, Any] = {}
        for field_name, field_data in fields.items():
            if not isinstance(field_name, str) or not isinstance(field_data, Mapping) or "value" not in field_data:
                add("INVALID_FIELD_ENTRY", "warning", "A field entry is malformed and was omitted.", [record_id], [source_ref])
                continue
            value = field_data.get("value")
            unit = field_data.get("unit", "")
            if not isinstance(unit, str):
                unit = ""
                add("INVALID_UNIT", "warning", "A declared unit is not a string.", [record_id], [source_ref])
            safe_fields[field_name] = {"value": value, "unit": unit}
            values_by_field.setdefault((field_name, unit), []).append((value, record_id))

        output_records.append({
            "record_id": record_id,
            "observed_at": observed_raw if isinstance(observed_raw, str) else None,
            "source_type": source_type,
            "source_reference": source_ref,
            "fields": safe_fields,
        })

    for (field_name, unit), entries in sorted(values_by_field.items()):
        distinct = []
        for value, record_id in entries:
            if not any(value == existing for existing in distinct):
                distinct.append(value)
        ids = [record_id for _, record_id in entries]
        refs = [r["source_reference"] for r in output_records if r["record_id"] in ids]
        if len(distinct) > 1:
            add(
                "CONFLICTING_FIELD_VALUES",
                "warning",
                f"Different values were supplied for field '{field_name}' with matching declared unit '{unit}'. No value was selected.",
                ids,
                refs,
            )

    units_by_field: Dict[str, set[str]] = {}
    for field_name, unit in values_by_field:
        units_by_field.setdefault(field_name, set()).add(unit)
    for field_name, units in sorted(units_by_field.items()):
        if len(units) > 1:
            add(
                "UNIT_VARIATION",
                "info",
                f"Field '{field_name}' appears with multiple declared units; values were not compared or converted.",
                [r["record_id"] for r in output_records if field_name in r["fields"]],
                [r["source_reference"] for r in output_records if field_name in r["fields"]],
            )

    findings.sort(key=lambda item: (item["code"], item["record_ids"], item["message"]))
    has_errors = any(f["severity"] == "error" for f in findings)
    has_warnings = any(f["severity"] == "warning" for f in findings)
    review_required = has_errors or has_warnings

    if has_errors:
        status = "partial"
    elif review_required:
        status = "needs_review"
    else:
        status = "completed"

    return {
        "request_id": request_id,
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "domain": domain,
        "status": status,
        "record_count": len(output_records),
        "findings": findings,
        "records": output_records,
        "limitations": list(LIMITATIONS),
        "human_review_required": review_required,
        "verification_status": "not_independently_verified",
    }
