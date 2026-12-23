"""FND-009 deterministic, offline contract checker and explicit field mapper."""
from __future__ import annotations

from typing import Any, Dict, List, Mapping

SKILL_ID = "axis.foundational.cross-system-interoperability"
SKILL_VERSION = "0.1.0"
LIMITATIONS = [
    "No live system connectivity, endpoint verification or protocol negotiation is performed.",
    "Contract versions and field definitions are caller-supplied declarations.",
    "Only explicit top-level field mappings and primitive type checks are supported.",
    "Mapping does not establish semantic equivalence, security or regulatory compliance.",
    "No authentication, authorisation, persistence, retries or data transmission is implemented.",
]


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _contract(value: Any, label: str) -> Dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be an object")
    result = dict(value)
    for key in ("system_id", "contract_id", "version"):
        _text(result.get(key), f"{label}.{key}")
    versions = result.get("supported_versions")
    if not isinstance(versions, list) or not versions or any(not isinstance(v, str) or not v.strip() for v in versions):
        raise ValueError(f"{label}.supported_versions must be a non-empty list of strings")
    fields = result.get("fields")
    if not isinstance(fields, list) or not fields or len(fields) > 200:
        raise ValueError(f"{label}.fields must be a non-empty list of at most 200 fields")
    seen = set()
    for field in fields:
        if not isinstance(field, Mapping):
            raise ValueError(f"{label} field definitions must be objects")
        name = _text(field.get("name"), f"{label}.field.name")
        if name in seen:
            raise ValueError(f"{label} contains duplicate field name: {name}")
        seen.add(name)
        if field.get("type") not in {"string", "number", "integer", "boolean", "object", "array", "null"}:
            raise ValueError(f"{label}.{name} has unsupported type")
        if not isinstance(field.get("required"), bool):
            raise ValueError(f"{label}.{name}.required must be boolean")
    if result["version"] not in versions:
        raise ValueError(f"{label}.version is not in its declared supported_versions")
    return result


def _matches(value: Any, expected: str) -> bool:
    if expected == "null":
        return value is None
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "string":
        return isinstance(value, str)
    if expected == "object":
        return isinstance(value, Mapping)
    if expected == "array":
        return isinstance(value, list)
    return False


def map_contract_record(payload: Mapping[str, Any]) -> Dict[str, Any]:
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    request_id = _text(payload.get("request_id"), "request_id")
    source = _contract(payload.get("source_contract"), "source_contract")
    target = _contract(payload.get("target_contract"), "target_contract")
    record = payload.get("record")
    if not isinstance(record, Mapping) or len(record) > 200:
        raise ValueError("record must be an object with at most 200 properties")
    field_map = payload.get("field_map")
    if not isinstance(field_map, list) or not field_map or len(field_map) > 200:
        raise ValueError("field_map must be a non-empty list of at most 200 mappings")

    source_fields = {f["name"]: f for f in source["fields"]}
    target_fields = {f["name"]: f for f in target["fields"]}
    pairs = []
    used_sources, used_targets = set(), set()
    for i, pair in enumerate(field_map):
        if not isinstance(pair, Mapping):
            raise ValueError(f"field_map[{i}] must be an object")
        src = _text(pair.get("source_field"), f"field_map[{i}].source_field")
        dst = _text(pair.get("target_field"), f"field_map[{i}].target_field")
        if src not in source_fields:
            raise ValueError(f"unknown source field: {src}")
        if dst not in target_fields:
            raise ValueError(f"unknown target field: {dst}")
        if src in used_sources or dst in used_targets:
            raise ValueError("field mappings must be one-to-one; duplicate source or target")
        used_sources.add(src)
        used_targets.add(dst)
        pairs.append((src, dst))

    findings: List[Dict[str, str]] = []
    mapped: Dict[str, Any] = {}
    for src, dst in pairs:
        if src not in record:
            if source_fields[src]["required"] or target_fields[dst]["required"]:
                findings.append({"code":"REQUIRED_FIELD_MISSING","severity":"error","message":f"Required mapped field '{src}' is missing."})
            else:
                findings.append({"code":"OPTIONAL_FIELD_ABSENT","severity":"info","message":f"Optional mapped field '{src}' is absent."})
            continue
        value = record[src]
        expected = target_fields[dst]["type"]
        if not _matches(value, expected):
            findings.append({"code":"FIELD_TYPE_MISMATCH","severity":"error","message":f"Field '{src}' does not match target type '{expected}' for '{dst}'."})
            continue
        mapped[dst] = value

    for name, definition in target_fields.items():
        if definition["required"] and name not in mapped:
            if not any(f["code"] == "REQUIRED_FIELD_MISSING" and f["message"].find(name) >= 0 for f in findings):
                findings.append({"code":"TARGET_REQUIRED_FIELD_UNMAPPED","severity":"error","message":f"Required target field '{name}' has no mapped value."})

    unmapped = sorted(k for k in record if k not in used_sources)
    if unmapped:
        findings.append({"code":"UNMAPPED_SOURCE_FIELDS","severity":"warning","message":"Source fields are preserved separately and were not copied to the target record."})

    errors = any(f["severity"] == "error" for f in findings)
    status = "needs_review" if errors else ("partial" if unmapped else "completed")
    return {
        "request_id": request_id,
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "status": status,
        "source_contract": {k: source[k] for k in ("system_id","contract_id","version")},
        "target_contract": {k: target[k] for k in ("system_id","contract_id","version")},
        "mapped_record": mapped,
        "unmapped_source_fields": unmapped,
        "findings": findings,
        "human_review_required": errors or bool(unmapped),
        "limitations": list(LIMITATIONS),
    }
