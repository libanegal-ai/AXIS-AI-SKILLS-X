"""Privacy-bounded roadside camera asset operations; metadata only."""
from __future__ import annotations
import hashlib, json, re, uuid
from datetime import datetime
from typing import Any, Mapping
from authorization import AuthorizationRequest, authorize

ENGINE_VERSION = "0.1.0"
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_PURPOSES = {"traffic_flow_monitoring", "road_asset_monitoring", "authorised_incident_evidence"}
_HEALTH = {"online", "degraded", "offline", "maintenance", "unknown"}
_FEED = {"available", "unavailable", "stale", "not_configured"}

class CameraOperationsError(ValueError): pass

def _id(value, field):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise CameraOperationsError("invalid " + field)
    return value

def _timestamp(value, field):
    if not isinstance(value, str) or len(value) > 64:
        raise CameraOperationsError(field + " must be ISO-8601 text")
    try: parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError: raise CameraOperationsError(field + " must be ISO-8601") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise CameraOperationsError(field + " must include timezone")
    return parsed

def _digest(value):
    try: raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    except (TypeError, ValueError): raise CameraOperationsError("input must be finite JSON-compatible data") from None
    return hashlib.sha256(raw).hexdigest()

class RoadsideCameraOperationsEngine:
    """Validate camera estate metadata and privacy controls, never process video."""
    def assess_asset(self, *, principal: Any, now: int, camera_ref: str,
                     operator_ref: str, jurisdiction_ref: str,
                     lawful_authority_ref: str, purpose: str,
                     privacy_review_ref: str, retention_days: int,
                     health_status: str, feed_status: str,
                     observed_at_utc: str, source_ref: str,
                     raw_video_included: bool = False,
                     biometric_processing_enabled: bool = False,
                     person_tracking_enabled: bool = False) -> dict[str, Any]:
        try:
            tenant, actor = str(uuid.UUID(principal.tenant_id)), str(uuid.UUID(principal.account_id))
        except (AttributeError, TypeError, ValueError):
            raise CameraOperationsError("authenticated principal requires UUID tenant_id and account_id") from None
        if getattr(principal.context, "tenant_id", None) != tenant or getattr(principal.context, "actor_id", None) != actor:
            raise CameraOperationsError("authenticated principal context does not match identity")
        authorize(principal, AuthorizationRequest(action="road.cameras.asset.assess",
            resource_tenant_id=tenant, required_permission="road.cameras.asset.assess",
            data_classification="internal", environment=principal.context.environment), now=now)
        camera = _id(camera_ref, "camera_ref")
        operator = _id(operator_ref, "operator_ref")
        jurisdiction = _id(jurisdiction_ref, "jurisdiction_ref")
        authority = _id(lawful_authority_ref, "lawful_authority_ref")
        privacy = _id(privacy_review_ref, "privacy_review_ref")
        source = _id(source_ref, "source_ref")
        if purpose not in _PURPOSES: raise CameraOperationsError("purpose is not in the permitted purpose catalogue")
        if isinstance(retention_days, bool) or not isinstance(retention_days, int) or not 1 <= retention_days <= 90:
            raise CameraOperationsError("retention_days must be between 1 and 90; longer retention needs separate review")
        if health_status not in _HEALTH: raise CameraOperationsError("unsupported health_status")
        if feed_status not in _FEED: raise CameraOperationsError("unsupported feed_status")
        observed = _timestamp(observed_at_utc, "observed_at_utc")
        if raw_video_included is not False or biometric_processing_enabled is not False or person_tracking_enabled is not False:
            raise CameraOperationsError("video payload, biometric processing and person tracking are not supported")
        if feed_status == "available" and health_status in {"offline", "maintenance"}:
            raise CameraOperationsError("feed status conflicts with camera health status")
        review_state = "human_review_required"
        if health_status in {"offline", "degraded"} or feed_status in {"unavailable", "stale"}:
            review_state = "maintenance_or_connectivity_review"
        return {
            "engine_version": ENGINE_VERSION, "tenant_id": tenant, "camera_ref": camera,
            "operator_ref": operator, "jurisdiction_ref": jurisdiction,
            "lawful_authority_ref": authority, "purpose": purpose,
            "privacy_review_ref": privacy, "retention_days": retention_days,
            "health_status": health_status, "feed_status": feed_status,
            "observed_at_utc": observed.isoformat(), "source_ref": source,
            "review_state": review_state, "human_review_required": True,
            "raw_video_processed": False, "biometric_processing": False,
            "person_tracking": False, "automated_enforcement": False,
            "input_sha256": _digest({"camera_ref": camera, "operator_ref": operator,
                "jurisdiction_ref": jurisdiction, "lawful_authority_ref": authority,
                "purpose": purpose, "privacy_review_ref": privacy, "retention_days": retention_days,
                "health_status": health_status, "feed_status": feed_status,
                "observed_at_utc": observed_at_utc, "source_ref": source}),
            "limitations": [
                "Authority and privacy-review references are caller-supplied and not legally verified.",
                "Only asset and operational status metadata are assessed; no video or image content is ingested.",
                "No facial recognition, biometric identification, persistent person tracking or profiling is provided.",
                "Retention configuration must be implemented and enforced by the host platform.",
                "No automated penalty, enforcement, dispatch or public-authority decision is made."
            ]
        }
