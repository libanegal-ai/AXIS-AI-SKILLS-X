"""Clean-room AXIS road infrastructure asset intelligence skill.
Metadata-only, deterministic and human-reviewed; no sensing or legal conclusions.
"""
from datetime import datetime, timezone
from hashlib import sha256
import json

ALLOWED_TYPES = {"road_sign", "barrier", "street_light", "drainage_asset", "road_surface_segment", "other"}
ALLOWED_STATES = {"operational", "damaged", "missing", "obstructed", "unknown"}
ALLOWED_PURPOSES = {"inventory", "maintenance_planning", "condition_review"}

def assess_asset(record, *, purpose, tenant_ref):
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    if purpose not in ALLOWED_PURPOSES:
        raise ValueError("unsupported purpose")
    if not isinstance(tenant_ref, str) or not tenant_ref.strip():
        raise ValueError("tenant_ref is required")
    required = {"asset_ref", "asset_type", "jurisdiction_ref", "authority_ref", "condition", "observed_at", "source_ref"}
    if required - record.keys():
        raise ValueError("missing required fields")
    if record["asset_type"] not in ALLOWED_TYPES or record["condition"] not in ALLOWED_STATES:
        raise ValueError("unsupported asset_type or condition")
    for key in ("asset_ref", "jurisdiction_ref", "authority_ref", "source_ref"):
        if not isinstance(record[key], str) or not record[key].strip():
            raise ValueError(f"{key} must be non-empty")
    try:
        observed = datetime.fromisoformat(record["observed_at"].replace("Z", "+00:00"))
        if observed.tzinfo is None:
            raise ValueError("observed_at must include timezone")
    except (AttributeError, TypeError):
        raise ValueError("observed_at must be an ISO-8601 timestamp")
    if not isinstance(record.get("confidence", 0), (int, float)) or isinstance(record.get("confidence", 0), bool) or not 0 <= record.get("confidence", 0) <= 1:
        raise ValueError("confidence must be between 0 and 1")
    digest = sha256(json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    follow_up = record["condition"] in {"damaged", "missing", "obstructed", "unknown"}
    return {
        "asset_ref": record["asset_ref"],
        "asset_type": record["asset_type"],
        "jurisdiction_ref": record["jurisdiction_ref"],
        "purpose": purpose,
        "condition": record["condition"],
        "observed_at": observed.astimezone(timezone.utc).isoformat(),
        "source_ref": record["source_ref"],
        "confidence": record.get("confidence", 0),
        "review_status": "human_review_required",
        "maintenance_follow_up_flag": follow_up,
        "source_record_sha256": digest,
        "limitations": ["caller-supplied metadata is not independently authenticated", "no legal or statutory compliance determination", "no road-safety certification or public instruction"]
    }
