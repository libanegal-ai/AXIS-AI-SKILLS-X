"""AXIS Parking Management Intelligence: clean-room metadata-only skill."""
from datetime import datetime
from hashlib import sha256
import json

PURPOSES = {"inventory", "capacity_planning", "occupancy_review"}
STATUSES = {"open", "closed", "restricted", "unknown"}

def assess_parking_facility(record, *, purpose, tenant_ref):
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    if purpose not in PURPOSES:
        raise ValueError("unsupported purpose")
    if not isinstance(tenant_ref, str) or not tenant_ref.strip():
        raise ValueError("tenant_ref is required")
    required = {"facility_ref", "operator_ref", "jurisdiction_ref", "source_ref", "observed_at", "status", "total_spaces", "occupied_spaces"}
    if required - record.keys():
        raise ValueError("missing required fields")
    for key in ("facility_ref", "operator_ref", "jurisdiction_ref", "source_ref"):
        if not isinstance(record[key], str) or not record[key].strip():
            raise ValueError(f"{key} must be non-empty")
    if record["status"] not in STATUSES:
        raise ValueError("unsupported status")
    try:
        observed = datetime.fromisoformat(record["observed_at"].replace("Z", "+00:00"))
        if observed.tzinfo is None:
            raise ValueError("timezone required")
    except (AttributeError, TypeError):
        raise ValueError("observed_at must be ISO-8601 with timezone")
    total, occupied = record["total_spaces"], record["occupied_spaces"]
    for name, value in (("total_spaces", total), ("occupied_spaces", occupied)):
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ValueError(f"{name} must be a non-negative integer")
    if occupied > total:
        raise ValueError("occupied_spaces cannot exceed total_spaces")
    if record["status"] in {"closed", "restricted", "unknown"}:
        available = None
    else:
        available = total - occupied
    digest = sha256(json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    return {
        "facility_ref": record["facility_ref"],
        "operator_ref": record["operator_ref"],
        "jurisdiction_ref": record["jurisdiction_ref"],
        "purpose": purpose,
        "status": record["status"],
        "observed_at": observed.isoformat(),
        "total_spaces": total,
        "occupied_spaces": occupied,
        "available_spaces_estimate": available,
        "availability_is_live": False,
        "review_status": "human_review_required",
        "source_ref": record["source_ref"],
        "source_record_sha256": digest,
        "limitations": [
            "availability is derived only from caller-supplied counts and is not live",
            "no sensor, barrier, camera, payment or booking integration",
            "no enforcement, penalty, pricing or access-control decision",
            "operator, source and jurisdiction references are not independently authenticated"
        ]
    }
