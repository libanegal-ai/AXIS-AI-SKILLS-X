"""AXIS Road Inspection Report Draft Builder.

Deterministic, read-only structuring of caller-supplied inspection notes.
No external data, network, diagnosis, severity scoring or safety decision.
"""
import datetime

SKILL_ID = "axis.road.inspection-report-draft-builder"
SKILL_VERSION = "0.1.0"
MAX_FINDINGS = 250
MAX_EVIDENCE_REFS = 100


def _text(value, field, maximum=2000, optional=False):
    if optional and value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{field}_must_be_string")
    cleaned = value.strip()
    if not cleaned and optional:
        return None
    if not cleaned or len(cleaned) > maximum:
        raise ValueError(f"{field}_invalid")
    return cleaned


def _date(value, field):
    cleaned = _text(value, field, 10)
    try:
        parsed = datetime.date.fromisoformat(cleaned)
    except ValueError:
        raise ValueError(f"{field}_invalid") from None
    if parsed.isoformat() != cleaned:
        raise ValueError(f"{field}_invalid")
    return cleaned


def _string_refs(value, field, maximum=MAX_EVIDENCE_REFS):
    if not isinstance(value, list) or len(value) > maximum:
        raise ValueError(f"{field}_invalid")
    refs = []
    for item in value:
        ref = _text(item, field, 200)
        refs.append(ref)
    if len(refs) != len(set(refs)):
        raise ValueError(f"{field}_duplicates")
    return refs


def run(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload_must_be_object")
    required = {
        "request_id", "asset_ref", "inspection_ref", "inspection_date",
        "inspector_ref", "source_ref", "findings"
    }
    if set(payload) != required:
        raise ValueError("payload_fields_mismatch")

    request_id = _text(payload["request_id"], "request_id", 120)
    asset_ref = _text(payload["asset_ref"], "asset_ref", 200)
    inspection_ref = _text(payload["inspection_ref"], "inspection_ref", 200)
    inspection_date = _date(payload["inspection_date"], "inspection_date")
    inspector_ref = _text(payload["inspector_ref"], "inspector_ref", 200)
    source_ref = _text(payload["source_ref"], "source_ref", 500)

    findings = payload["findings"]
    if not isinstance(findings, list) or len(findings) > MAX_FINDINGS:
        raise ValueError("findings_invalid")

    structured = []
    seen_refs = set()
    for index, finding in enumerate(findings):
        if not isinstance(finding, dict) or set(finding) != {
            "finding_ref", "category", "description", "evidence_refs"
        }:
            raise ValueError(f"finding_{index}_fields_mismatch")
        finding_ref = _text(finding["finding_ref"], "finding_ref", 200)
        if finding_ref in seen_refs:
            raise ValueError("finding_ref_duplicate")
        seen_refs.add(finding_ref)

        category = _text(finding["category"], "category", 40)
        if category not in {"observation", "measurement", "document", "condition", "other"}:
            raise ValueError("finding_category_invalid")
        description = _text(finding["description"], "description", 4000)
        evidence_refs = _string_refs(finding["evidence_refs"], "evidence_refs")
        structured.append({
            "sequence": index + 1,
            "finding_ref": finding_ref,
            "category": category,
            "description": description,
            "evidence_refs": evidence_refs,
            "evidence_count": len(evidence_refs),
            "source_ref": source_ref
        })

    missing_context = []
    if not findings:
        missing_context.append("No inspection findings were supplied.")
    if any(not item["evidence_refs"] for item in structured):
        missing_context.append("One or more findings have no linked evidence reference.")
    if not inspector_ref:
        missing_context.append("Inspector reference is unavailable.")

    return {
        "request_id": request_id,
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "report_status": "draft_for_human_review",
        "asset_ref": asset_ref,
        "inspection_ref": inspection_ref,
        "inspection_date": inspection_date,
        "inspector_ref": inspector_ref,
        "source_ref": source_ref,
        "findings": structured,
        "finding_count": len(structured),
        "missing_context": missing_context,
        "human_review_required": True,
        "safety_or_roadworthiness_determined": False,
        "evidence_authenticity_verified": False,
        "limitations": [
            "Only caller-supplied text and references are structured; source identity and accuracy are not authenticated.",
            "Evidence files are not opened, hashed, signed, or verified.",
            "No diagnosis, severity, urgency, safety, roadworthiness, statutory inspection, or compliance decision is made.",
            "A qualified authorised person must review the draft before any operational use."
        ]
    }
