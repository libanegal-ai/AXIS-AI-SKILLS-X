"""First-party AXIS Aviation skill: Aircraft Asset & Configuration Intelligence."""
from datetime import datetime
import hashlib, json

SKILL_ID = "axis.aviation.aircraft-asset-configuration-intelligence"
ASSESSMENT_TYPE = "aircraft_configuration_context"
ALLOWED_PURPOSES = {"aircraft_configuration_context", "evidence_summary", "human_review"}
FORBIDDEN_KEYS = {"actuator_command", "control_signal", "movement_authority", "safety_interlock_override", "remote_start", "remote_stop", "person_name", "biometric_template", "face_image"}
REQUIRED = {"tenant_ref", "asset_ref", "source_ref", "observed_at", "evidence_refs"}

def assess(record, *, tenant_ref, purpose="aircraft_configuration_context"):
    """Return a traceable informational assessment; never issue operational control."""
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    if not isinstance(tenant_ref, str) or not tenant_ref.strip():
        raise ValueError("tenant_ref is required")
    if purpose not in ALLOWED_PURPOSES:
        raise ValueError("purpose is not allowlisted")
    if FORBIDDEN_KEYS.intersection(record):
        raise ValueError("control or disallowed personal-data fields are prohibited")
    missing = REQUIRED.difference(record)
    if missing:
        raise ValueError("missing required fields: " + ",".join(sorted(missing)))
    for field in ("tenant_ref", "asset_ref", "source_ref"):
        value = record.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(field + " must be a non-empty string")
    if record["tenant_ref"] != tenant_ref:
        raise ValueError("tenant scope mismatch")
    if not isinstance(record["evidence_refs"], list) or not all(isinstance(x, str) and x.strip() for x in record["evidence_refs"]):
        raise ValueError("evidence_refs must be a list of non-empty references")
    if not record["evidence_refs"]:
        raise ValueError("at least one evidence reference is required")
    try:
        stamp = datetime.fromisoformat(record["observed_at"].replace("Z", "+00:00"))
    except (TypeError, ValueError, AttributeError):
        raise ValueError("observed_at must be an ISO-8601 timestamp")
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError("observed_at must include a timezone")
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return {
        "skill_id": SKILL_ID,
        "assessment_type": ASSESSMENT_TYPE,
        "tenant_ref": tenant_ref,
        "asset_ref": record["asset_ref"],
        "source_ref": record["source_ref"],
        "evidence_refs": list(record["evidence_refs"]),
        "observed_at": record["observed_at"],
        "result_class": "INFORMATIONAL",
        "human_review_required": True,
        "operational_control_issued": False,
        "record_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
    }
