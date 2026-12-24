"""First-party AXIS Safety & Security Skill: informational evidence triage only."""
from datetime import datetime
import hashlib
import json

SKILL_ID = "axis.safety_security.business-continuity-dependency-intelligence"
ASSESSMENT_TYPE = "business_continuity_dependency_intelligence"
FORBIDDEN_KEYS = {
    "face_image", "face_embedding", "biometric_template", "fingerprint",
    "voiceprint", "weapon_target", "actuator_command", "control_signal",
    "safety_interlock_override", "remote_unlock", "remote_shutdown",
    "person_name", "national_id", "passport_number", "continuous_gps_track",
    "covert_tracking", "credential_secret",
}
REQUIRED = {"tenant_ref", "subject_ref", "source_ref", "observed_at", "evidence_refs", "observations"}

def assess(record, *, tenant_ref):
    """Prioritise supplied observations; never dispatch, control or autonomously intervene."""
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    if not isinstance(tenant_ref, str) or not tenant_ref.strip():
        raise ValueError("tenant_ref is required")
    if FORBIDDEN_KEYS.intersection(record):
        raise ValueError("biometric, direct personal, covert tracking or control fields are prohibited")
    missing = REQUIRED.difference(record)
    if missing:
        raise ValueError("missing required fields: " + ",".join(sorted(missing)))
    for field in ("tenant_ref", "subject_ref", "source_ref"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise ValueError(field + " must be a non-empty string")
    if record["tenant_ref"] != tenant_ref:
        raise ValueError("tenant scope mismatch")
    try:
        stamp = datetime.fromisoformat(record["observed_at"].replace("Z", "+00:00"))
    except (TypeError, ValueError, AttributeError):
        raise ValueError("observed_at must be an ISO-8601 timestamp")
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError("observed_at must include a timezone")
    evidence = record["evidence_refs"]
    observations = record["observations"]
    if not isinstance(evidence, list) or not evidence or len(evidence) > 100:
        raise ValueError("evidence_refs must contain 1..100 references")
    if any(not isinstance(x, str) or not x.strip() for x in evidence):
        raise ValueError("evidence references must be non-empty strings")
    if not isinstance(observations, list) or not observations or len(observations) > 100:
        raise ValueError("observations must contain 1..100 entries")
    max_severity = 0
    for item in observations:
        if not isinstance(item, dict) or set(item) - {"observation_code", "severity", "evidence_ref", "note"}:
            raise ValueError("observation shape is invalid")
        if not isinstance(item.get("observation_code"), str) or not item["observation_code"].strip():
            raise ValueError("observation_code is required")
        severity = item.get("severity")
        if isinstance(severity, bool) or not isinstance(severity, int) or not 1 <= severity <= 5:
            raise ValueError("severity must be an integer from 1 to 5")
        if item.get("evidence_ref") not in evidence:
            raise ValueError("every observation must reference supplied evidence")
        max_severity = max(max_severity, severity)
    # This is a transparent priority mapping of supplied observations, not a risk prediction.
    priority = "ROUTINE" if max_severity <= 1 else "ELEVATED" if max_severity == 2 else "HIGH" if max_severity <= 4 else "CRITICAL"
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return {
        "skill_id": SKILL_ID,
        "assessment_type": ASSESSMENT_TYPE,
        "tenant_ref": tenant_ref,
        "subject_ref": record["subject_ref"],
        "source_ref": record["source_ref"],
        "evidence_refs": list(evidence),
        "observed_at": record["observed_at"],
        "priority_band": priority,
        "observation_count": len(observations),
        "result_class": "INFORMATIONAL",
        "human_review_required": True,
        "automated_action_issued": False,
        "record_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
    }
