"""AXIS Road Traffic & Mobility Flow Intelligence: aggregate-only analysis."""
from datetime import datetime
from hashlib import sha256
import json
import math

PURPOSES = {"flow_summary", "trend_comparison", "capacity_planning"}
def analyse_flow(record, *, purpose, tenant_ref):
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    if purpose not in PURPOSES:
        raise ValueError("unsupported purpose")
    if not isinstance(tenant_ref, str) or not tenant_ref.strip():
        raise ValueError("tenant_ref is required")
    required = {"segment_ref", "jurisdiction_ref", "source_ref", "window_start", "window_end", "vehicle_count"}
    if required - record.keys():
        raise ValueError("missing required fields")
    for key in ("segment_ref", "jurisdiction_ref", "source_ref"):
        if not isinstance(record[key], str) or not record[key].strip():
            raise ValueError(f"{key} must be non-empty")
    try:
        start = datetime.fromisoformat(record["window_start"].replace("Z", "+00:00"))
        end = datetime.fromisoformat(record["window_end"].replace("Z", "+00:00"))
        if start.tzinfo is None or end.tzinfo is None or end <= start:
            raise ValueError("time window must be timezone-aware and positive")
    except (AttributeError, TypeError):
        raise ValueError("window values must be ISO-8601 timestamps")
    count = record["vehicle_count"]
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError("vehicle_count must be a non-negative integer")
    speed = record.get("mean_speed_kph")
    if speed is not None and (not isinstance(speed, (int, float)) or isinstance(speed, bool) or not math.isfinite(speed) or speed < 0):
        raise ValueError("mean_speed_kph must be a finite non-negative number")
    # The package accepts aggregate counts only; identifiers for people or individual vehicles are forbidden.
    forbidden = {"person_id", "driver_id", "vehicle_id", "registration_number", "face_embedding", "device_id"}
    if forbidden.intersection(record):
        raise ValueError("individual or identifying fields are not accepted")
    duration_minutes = (end - start).total_seconds() / 60
    rate = count / duration_minutes
    digest = sha256(json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    return {
        "segment_ref": record["segment_ref"],
        "jurisdiction_ref": record["jurisdiction_ref"],
        "purpose": purpose,
        "window_start": start.isoformat(),
        "window_end": end.isoformat(),
        "window_duration_minutes": duration_minutes,
        "aggregate_vehicle_count": count,
        "vehicles_per_minute": round(rate, 6),
        "mean_speed_kph": speed,
        "congestion_classification": None,
        "review_status": "human_review_required",
        "source_ref": record["source_ref"],
        "source_record_sha256": digest,
        "limitations": [
            "aggregate caller-supplied data only; no individual tracking or identification",
            "no live traffic feed, camera analysis, sensor connection or data-source authentication",
            "no universal congestion threshold or road-capacity conclusion",
            "no traffic signal control, routing command, enforcement or public safety instruction",
            "tenant isolation, lawful purpose, aggregation and retention controls are host responsibilities"
        ]
    }
