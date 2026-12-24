"""AXIS Road Incident & Evidence Management - clean-room metadata-only skill."""
from datetime import datetime
from hashlib import sha256
import json

INCIDENT_TYPES = {"collision_report", "road_obstruction", "road_damage", "hazard_report", "other"}
EVIDENCE_TYPES = {"photo_ref", "video_ref", "document_ref", "witness_statement_ref", "sensor_record_ref", "other"}
PURPOSES = {"incident_intake", "evidence_indexing", "case_review"}
STATUSES = {"reported", "under_review", "closed", "unknown"}

def build_incident_record(record, *, purpose, tenant_ref):
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    if purpose not in PURPOSES:
        raise ValueError("unsupported purpose")
    if not isinstance(tenant_ref, str) or not tenant_ref.strip():
        raise ValueError("tenant_ref is required")
    required = {"incident_ref", "incident_type", "jurisdiction_ref", "report_source_ref", "reported_at", "status", "evidence_refs"}
    if required - record.keys():
        raise ValueError("missing required fields")
    for key in ("incident_ref", "jurisdiction_ref", "report_source_ref"):
        if not isinstance(record[key], str) or not record[key].strip():
            raise ValueError(f"{key} must be non-empty")
    if record["incident_type"] not in INCIDENT_TYPES or record["status"] not in STATUSES:
        raise ValueError("unsupported incident_type or status")
    try:
        reported = datetime.fromisoformat(record["reported_at"].replace("Z", "+00:00"))
        if reported.tzinfo is None:
            raise ValueError("timezone required")
    except (AttributeError, TypeError):
        raise ValueError("reported_at must be ISO-8601 with timezone")
    refs = record["evidence_refs"]
    if not isinstance(refs, list) or len(refs) > 100:
        raise ValueError("evidence_refs must be a list of at most 100 items")
    clean_refs = []
    seen = set()
    for item in refs:
        if not isinstance(item, dict) or set(item) - {"evidence_ref", "evidence_type", "captured_at", "content_sha256"}:
            raise ValueError("invalid evidence reference object")
        if not {"evidence_ref", "evidence_type"} <= item.keys():
            raise ValueError("evidence_ref and evidence_type are required")
        ref = item["evidence_ref"]
        if not isinstance(ref, str) or not ref.strip() or ref in seen:
            raise ValueError("evidence_ref must be unique and non-empty")
        if item["evidence_type"] not in EVIDENCE_TYPES:
            raise ValueError("unsupported evidence_type")
        seen.add(ref)
        entry = {"evidence_ref": ref, "evidence_type": item["evidence_type"]}
        if "captured_at" in item:
            try:
                captured = datetime.fromisoformat(item["captured_at"].replace("Z", "+00:00"))
                if captured.tzinfo is None:
                    raise ValueError("timezone required")
                entry["captured_at"] = captured.isoformat()
            except (AttributeError, TypeError):
                raise ValueError("captured_at must be ISO-8601 with timezone")
        if "content_sha256" in item:
            digest = item["content_sha256"]
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError("content_sha256 must be a lowercase SHA-256 hex digest")
            entry["content_sha256"] = digest
        clean_refs.append(entry)
    source_digest = sha256(json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    return {
        "incident_ref": record["incident_ref"],
        "incident_type": record["incident_type"],
        "jurisdiction_ref": record["jurisdiction_ref"],
        "purpose": purpose,
        "reported_at": reported.isoformat(),
        "status": record["status"],
        "report_source_ref": record["report_source_ref"],
        "evidence_refs": clean_refs,
        "evidence_count": len(clean_refs),
        "review_status": "human_review_required",
        "source_record_sha256": source_digest,
        "limitations": [
            "evidence references and source claims are caller-supplied and not authenticated",
            "evidence bytes are not uploaded, opened, retained, or independently hashed",
            "no fault, liability, injury, urgency, legal or insurance determination",
            "no emergency dispatch, enforcement, public alert or operational instruction",
            "host must enforce tenant isolation, access control, retention and privacy safeguards"
        ]
    }
