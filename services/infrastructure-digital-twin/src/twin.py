"""Deterministic, read-only AXIS infrastructure digital-twin snapshot core.

This module validates caller-supplied evidence snapshots. It does not connect to
physical systems, ingest live telemetry, persist data, or issue control actions.
"""
from __future__ import annotations
from datetime import datetime
import hashlib
import json

class TwinValidationError(ValueError):
    pass

def _timestamp(value: str) -> None:
    if not isinstance(value, str):
        raise TwinValidationError("observed_at must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise TwinValidationError("observed_at must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise TwinValidationError("observed_at must include a timezone")

def validate_snapshot(records: list[dict], *, tenant_ref: str, max_assets: int = 10000) -> dict:
    """Validate one bounded, tenant-scoped asset graph snapshot."""
    if not isinstance(tenant_ref, str) or not tenant_ref.strip():
        raise TwinValidationError("tenant_ref is required")
    if not isinstance(records, list) or not records or len(records) > max_assets:
        raise TwinValidationError("snapshot must contain 1..max_assets records")
    seen = set()
    normalised = []
    relationship_count = 0
    for record in records:
        if not isinstance(record, dict):
            raise TwinValidationError("each asset record must be an object")
        if set(record) - {"tenant_ref","asset_ref","site_ref","source_ref","observed_at","evidence_refs","attributes","relationships"}:
            raise TwinValidationError("unsupported or sensitive record field")
        required = {"tenant_ref","asset_ref","site_ref","source_ref","observed_at","evidence_refs","attributes"}
        if required - set(record):
            raise TwinValidationError("required asset fields are missing")
        for key in ("tenant_ref","asset_ref","site_ref","source_ref"):
            if not isinstance(record[key], str) or not record[key].strip():
                raise TwinValidationError(key + " must be a non-empty string")
        if record["tenant_ref"] != tenant_ref:
            raise TwinValidationError("tenant scope mismatch")
        if record["asset_ref"] in seen:
            raise TwinValidationError("duplicate asset_ref")
        seen.add(record["asset_ref"])
        _timestamp(record["observed_at"])
        refs = record["evidence_refs"]
        if not isinstance(refs, list) or not refs or len(refs) > 100 or len(set(refs)) != len(refs):
            raise TwinValidationError("evidence_refs must contain 1..100 unique references")
        if any(not isinstance(ref, str) or not ref.strip() for ref in refs):
            raise TwinValidationError("evidence references must be non-empty strings")
        attrs = record["attributes"]
        if not isinstance(attrs, dict) or not attrs or len(attrs) > 64:
            raise TwinValidationError("attributes must contain 1..64 fields")
        for key, value in attrs.items():
            if not isinstance(key, str) or not key.strip() or isinstance(value, (dict, list)):
                raise TwinValidationError("attributes must be flat scalar values")
        relationships = record.get("relationships", [])
        if not isinstance(relationships, list) or len(relationships) > 500:
            raise TwinValidationError("relationships must contain at most 500 entries")
        for edge in relationships:
            if not isinstance(edge, dict) or set(edge) - {"target_ref","relationship_type","evidence_ref"}:
                raise TwinValidationError("relationship shape is invalid")
            if not isinstance(edge.get("target_ref"), str) or not edge["target_ref"].strip():
                raise TwinValidationError("relationship target_ref is required")
            if edge["target_ref"] == record["asset_ref"]:
                raise TwinValidationError("self-referential relationship is not allowed")
            if not isinstance(edge.get("relationship_type"), str) or not edge["relationship_type"].strip():
                raise TwinValidationError("relationship_type is required")
            if edge.get("evidence_ref") not in refs:
                raise TwinValidationError("relationship evidence must be present in source evidence_refs")
        relationship_count += len(relationships)
        normalised.append({
            "tenant_ref": tenant_ref,
            "asset_ref": record["asset_ref"],
            "site_ref": record["site_ref"],
            "source_ref": record["source_ref"],
            "observed_at": record["observed_at"],
            "evidence_refs": sorted(refs),
            "attributes": dict(sorted(attrs.items())),
            "relationships": sorted(relationships, key=lambda x: (x["target_ref"], x["relationship_type"], x["evidence_ref"])),
        })
    known = {r["asset_ref"] for r in normalised}
    for record in normalised:
        for edge in record["relationships"]:
            if edge["target_ref"] not in known:
                raise TwinValidationError("relationship target is outside supplied snapshot")
    normalised.sort(key=lambda x: x["asset_ref"])
    canonical = json.dumps(normalised, sort_keys=True, separators=(",",":"), ensure_ascii=False, allow_nan=False)
    return {
        "tenant_ref": tenant_ref,
        "asset_count": len(normalised),
        "relationship_count": relationship_count,
        "records": normalised,
        "snapshot_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "result_class": "INFORMATIONAL",
        "human_review_required": True,
        "automated_action_issued": False,
    }

def compare_snapshots(previous: dict, current: dict) -> dict:
    """Compare two already validated snapshots without asserting live asset state."""
    if not isinstance(previous, dict) or not isinstance(current, dict):
        raise TwinValidationError("snapshots must be objects")
    if previous.get("tenant_ref") != current.get("tenant_ref"):
        raise TwinValidationError("tenant scope mismatch between snapshots")
    old = {r["asset_ref"]: r for r in previous.get("records", [])}
    new = {r["asset_ref"]: r for r in current.get("records", [])}
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    changed = []
    for asset_ref in sorted(old.keys() & new.keys()):
        if old[asset_ref]["attributes"] != new[asset_ref]["attributes"] or old[asset_ref]["relationships"] != new[asset_ref]["relationships"]:
            changed.append(asset_ref)
    return {
        "tenant_ref": current["tenant_ref"],
        "added_asset_refs": added,
        "removed_asset_refs": removed,
        "changed_asset_refs": changed,
        "result_class": "INFORMATIONAL",
        "human_review_required": True,
        "automated_action_issued": False,
    }
