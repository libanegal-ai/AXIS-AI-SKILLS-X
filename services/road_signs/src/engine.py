"Road Sign Inventory & Condition Triage Engine for AXIS."""
from __future__ import annotations
import hashlib, json, re, uuid
from datetime import datetime
from typing import Any, Mapping
from authorization import AuthorizationRequest, authorize

ENGINE_VERSION = "0.1.0"
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_STATES = {"good", "damaged", "missing", "obstructed", "visibility_concern", "unknown"}
_URGENCY = {"routine", "prompt_review", "urgent_review"}

class RoadSignError(ValueError): pass

def _id(value, field):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise RoadSignError("invalid " + field)
    return value

def _digest(value):
    try:
        raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    except (TypeError, ValueError):
        raise RoadSignError("input must be finite JSON-compatible data") from None
    return hashlib.sha256(raw).hexdigest()

def _time(value):
    if not isinstance(value, str) or len(value) > 64:
        raise RoadSignError("observed_at_utc must be ISO-8601 text")
    try: parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError: raise RoadSignError("observed_at_utc must be ISO-8601") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise RoadSignError("observed_at_utc must include a timezone")
    return parsed

class RoadSignIntelligenceEngine:
    """Validate authorised sign observations and produce human-review records."""
    def assess(self, *, principal: Any, now: int, sign_ref: str,
               jurisdiction_ref: str, road_authority_ref: str, sign_type: str,
               location: Mapping[str, Any], observation: Mapping[str, Any]) -> dict[str, Any]:
        try:
            tenant, actor = str(uuid.UUID(principal.tenant_id)), str(uuid.UUID(principal.account_id))
        except (AttributeError, TypeError, ValueError):
            raise RoadSignError("authenticated principal requires UUID tenant_id and account_id") from None
        if getattr(principal.context, "tenant_id", None) != tenant or getattr(principal.context, "actor_id", None) != actor:
            raise RoadSignError("authenticated principal context does not match identity")
        authorize(principal, AuthorizationRequest(action="road.signs.assess",
            resource_tenant_id=tenant, required_permission="road.signs.assess",
            data_classification="internal", environment=principal.context.environment), now=now)
        sign, jurisdiction = _id(sign_ref, "sign_ref"), _id(jurisdiction_ref, "jurisdiction_ref")
        authority, kind = _id(road_authority_ref, "road_authority_ref"), _id(sign_type, "sign_type")
        if not isinstance(location, Mapping) or set(location) != {"latitude", "longitude", "location_source_ref"}:
            raise RoadSignError("location requires latitude, longitude and location_source_ref")
        lat, lon = location["latitude"], location["longitude"]
        if isinstance(lat, bool) or not isinstance(lat, (int, float)) or not -90 <= lat <= 90:
            raise RoadSignError("latitude outside valid coordinate range")
        if isinstance(lon, bool) or not isinstance(lon, (int, float)) or not -180 <= lon <= 180:
            raise RoadSignError("longitude outside valid coordinate range")
        location_source = _id(location["location_source_ref"], "location_source_ref")
        required = {"condition", "urgency", "observed_at_utc", "source_ref", "reporter_ref", "confidence", "notes"}
        if not isinstance(observation, Mapping) or set(observation) != required:
            raise RoadSignError("observation has invalid shape")
        condition, urgency = observation["condition"], observation["urgency"]
        if condition not in _STATES: raise RoadSignError("unsupported sign condition")
        if urgency not in _URGENCY: raise RoadSignError("unsupported review urgency")
        observed_at = _time(observation["observed_at_utc"])
        source, reporter = _id(observation["source_ref"], "source_ref"), _id(observation["reporter_ref"], "reporter_ref")
        confidence = observation["confidence"]
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise RoadSignError("confidence must be between 0 and 1")
        notes = observation["notes"]
        if notes is not None and (not isinstance(notes, str) or len(notes) > 1000):
            raise RoadSignError("notes must be text up to 1000 characters or null")
        if condition in {"damaged", "missing", "obstructed", "visibility_concern"} and urgency == "routine":
            urgency = "prompt_review"
        if condition in {"damaged", "missing", "obstructed"} and confidence < 0.5:
            urgency = "prompt_review"
        return {"engine_version": ENGINE_VERSION, "tenant_id": tenant, "sign_ref": sign,
            "jurisdiction_ref": jurisdiction, "road_authority_ref": authority, "sign_type": kind,
            "location": {"latitude": lat, "longitude": lon, "source_ref": location_source},
            "condition": condition, "review_urgency": urgency, "observed_at_utc": observed_at.isoformat(),
            "source_ref": source, "reporter_ref": reporter, "confidence": confidence,
            "human_confirmation_required": True, "statutory_compliance_determined": False,
            "traffic_control_action": "none",
            "input_sha256": _digest({"sign_ref": sign, "jurisdiction_ref": jurisdiction,
                "road_authority_ref": authority, "sign_type": kind, "location": location, "observation": observation}),
            "limitations": [
                "Condition and confidence are reporter-supplied and not independently verified.",
                "No image recognition, legal interpretation or statutory/road-safety certification is performed.",
                "Urgency is advisory; the responsible road authority determines response priority.",
                "No traffic-control, penalty, enforcement or road-user instruction is issued."
            ]}
