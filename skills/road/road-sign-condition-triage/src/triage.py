"""Deterministic, read-only road-sign observation triage reference."""
from __future__ import annotations
import hashlib
import json
import math
from datetime import datetime

VERSION = "0.1.0"
CONDITIONS = {"good", "damaged", "missing", "obstructed", "visibility_concern", "unknown"}
URGENCIES = {"routine", "prompt_review", "urgent_review"}
ESCALATE = {"damaged", "missing", "obstructed", "visibility_concern"}
LIMITATIONS = [
    "Condition, confidence, location and authority references are caller-supplied and not independently verified.",
    "No image recognition, legal interpretation, statutory compliance or road-safety certification is performed.",
    "Urgency is advisory; the responsible authority determines response priority.",
    "No traffic-control, penalty, enforcement, public instruction or maintenance dispatch action is issued."
]

def _text(value, field, maximum=128):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError(field + "_invalid")
    return value.strip()

def _timestamp(value):
    if not isinstance(value, str) or len(value) > 64:
        raise ValueError("observed_at_utc_invalid")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("observed_at_utc_invalid") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("observed_at_utc_timezone_required")
    return parsed.isoformat().replace("+00:00", "Z")

def assess_observation(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload_must_be_object")
    required = {"sign_ref", "jurisdiction_ref", "road_authority_ref", "sign_type", "location", "observation"}
    if set(payload) != required:
        raise ValueError("input_fields_mismatch")
    sign = _text(payload["sign_ref"], "sign_ref")
    jurisdiction = _text(payload["jurisdiction_ref"], "jurisdiction_ref")
    authority = _text(payload["road_authority_ref"], "road_authority_ref")
    sign_type = _text(payload["sign_type"], "sign_type")
    location = payload["location"]
    if not isinstance(location, dict) or set(location) != {"latitude", "longitude", "location_source_ref"}:
        raise ValueError("location_fields_mismatch")
    lat, lon = location["latitude"], location["longitude"]
    if isinstance(lat, bool) or not isinstance(lat, (int, float)) or not math.isfinite(lat) or not -90 <= lat <= 90:
        raise ValueError("latitude_invalid")
    if isinstance(lon, bool) or not isinstance(lon, (int, float)) or not math.isfinite(lon) or not -180 <= lon <= 180:
        raise ValueError("longitude_invalid")
    location_source = _text(location["location_source_ref"], "location_source_ref")
    obs = payload["observation"]
    obs_fields = {"condition", "urgency", "observed_at_utc", "source_ref", "reporter_ref", "confidence", "notes"}
    if not isinstance(obs, dict) or set(obs) != obs_fields:
        raise ValueError("observation_fields_mismatch")
    condition, urgency = obs["condition"], obs["urgency"]
    if condition not in CONDITIONS:
        raise ValueError("condition_unsupported")
    if urgency not in URGENCIES:
        raise ValueError("urgency_unsupported")
    timestamp = _timestamp(obs["observed_at_utc"])
    source = _text(obs["source_ref"], "source_ref")
    reporter = _text(obs["reporter_ref"], "reporter_ref")
    confidence = obs["confidence"]
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not math.isfinite(confidence) or not 0 <= confidence <= 1:
        raise ValueError("confidence_invalid")
    notes = obs["notes"]
    if notes is not None and (not isinstance(notes, str) or len(notes) > 1000):
        raise ValueError("notes_invalid")
    if condition in ESCALATE and urgency == "routine":
        urgency = "prompt_review"
    if condition in {"damaged", "missing", "obstructed"} and confidence < 0.5:
        urgency = "prompt_review"
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    return {
        "skill_version": VERSION, "sign_ref": sign, "jurisdiction_ref": jurisdiction,
        "road_authority_ref": authority, "sign_type": sign_type,
        "location": {"latitude": lat, "longitude": lon, "source_ref": location_source},
        "condition": condition, "review_urgency": urgency, "observed_at_utc": timestamp,
        "source_ref": source, "reporter_ref": reporter, "reporter_confidence": confidence,
        "human_confirmation_required": True, "statutory_compliance_determined": False,
        "traffic_control_action": "none", "input_sha256": hashlib.sha256(canonical).hexdigest(),
        "limitations": list(LIMITATIONS)
    }
