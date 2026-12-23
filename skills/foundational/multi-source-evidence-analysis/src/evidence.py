"""FND-004 deterministic, read-only evidence comparison."""
from __future__ import annotations

import json
from typing import Any, Dict, List, Mapping, Tuple

SKILL_ID = "axis.foundational.multi-source-evidence-analysis"
SKILL_VERSION = "0.1.0"
SOURCE_TYPES = {"document", "system", "sensor", "human", "api", "other"}
ASSERTION_STATUSES = {
    "user_reported", "system_reported", "document_reported",
    "sensor_reported", "human_reviewed",
}
LIMITATIONS = [
    "Evidence sources and contents are not independently authenticated.",
    "Only exact structured-value equality is compared; semantic equivalence is not inferred.",
    "Agreement does not establish truth, source independence or source authority.",
    "Conflicts are flagged for human review and are not resolved automatically.",
]


def _canonical(value: Any) -> str:
    """Stable JSON representation for exact structured-value comparison."""
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError("evidence value must be JSON-compatible") from exc


def analyse_evidence(payload: Mapping[str, Any]) -> Dict[str, Any]:
    """Group evidence by exact subject/claim key and compare supplied values."""
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    request_id = payload.get("request_id")
    records = payload.get("evidence_records")
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be a non-empty string")
    if not isinstance(records, list) or not records:
        raise ValueError("evidence_records must be a non-empty list")

    seen_ids = set()
    groups: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    findings: List[Dict[str, Any]] = []

    def add_finding(code: str, severity: str, message: str,
                    record_ids: List[str] | None = None) -> None:
        findings.append({
            "code": code, "severity": severity, "message": message,
            "record_ids": sorted(record_ids or []),
        })

    for index, record in enumerate(records):
        if not isinstance(record, Mapping):
            add_finding("INVALID_EVIDENCE_RECORD", "error",
                        f"Evidence record at index {index} is not an object.")
            continue

        record_id = record.get("record_id")
        subject_id = record.get("subject_id")
        claim_key = record.get("claim_key")
        source_reference = record.get("source_reference")
        source_type = record.get("source_type")
        assertion_status = record.get("assertion_status")

        if not all(isinstance(v, str) and v.strip()
                   for v in (record_id, subject_id, claim_key)):
            add_finding("MISSING_REQUIRED_IDENTIFIER", "error",
                        f"Evidence record at index {index} lacks a valid record, subject or claim identifier.")
            continue
        if record_id in seen_ids:
            raise ValueError(f"duplicate record_id: {record_id}")
        seen_ids.add(record_id)

        if not isinstance(source_reference, str) or not source_reference.strip():
            add_finding("MISSING_SOURCE_REFERENCE", "warning",
                        f"Record '{record_id}' has no source reference.", [record_id])
            source_reference = "unprovided"
        if source_type not in SOURCE_TYPES:
            add_finding("UNKNOWN_SOURCE_TYPE", "warning",
                        f"Record '{record_id}' has an unknown source type.", [record_id])
            source_type = "other"
        if assertion_status not in ASSERTION_STATUSES:
            add_finding("UNKNOWN_ASSERTION_STATUS", "warning",
                        f"Record '{record_id}' has an unknown assertion status.", [record_id])
            assertion_status = "unspecified"

        # Validate value serialisability now, before grouping.
        _canonical(record.get("value"))
        clean = {
            "record_id": record_id,
            "value": record.get("value"),
            "source_reference": source_reference,
            "source_type": source_type,
            "assertion_status": assertion_status,
            "observed_at": record.get("observed_at"),
            "content_digest": record.get("content_digest"),
            "fact_status": "supplied_evidence_assertion_not_independently_verified",
        }
        groups.setdefault((subject_id, claim_key), []).append(clean)

    output_groups = []
    for (subject_id, claim_key), group_records in sorted(groups.items()):
        group_records = sorted(group_records, key=lambda item: item["record_id"])
        record_ids = [item["record_id"] for item in group_records]
        distinct_values = {_canonical(item["value"]) for item in group_records}
        if len(group_records) == 1:
            comparison_status = "single_source"
            add_finding("SINGLE_SOURCE_CLAIM", "info",
                        f"Claim '{claim_key}' has only one supplied evidence record; no comparison is possible.",
                        record_ids)
        elif len(distinct_values) == 1:
            comparison_status = "exact_agreement"
        else:
            comparison_status = "conflict"
            add_finding("EVIDENCE_VALUE_CONFLICT", "error",
                        f"Claim '{claim_key}' has unequal supplied values across evidence records.",
                        record_ids)
        output_groups.append({
            "subject_id": subject_id,
            "claim_key": claim_key,
            "record_ids": record_ids,
            "source_count": len(group_records),
            "comparison_status": comparison_status,
            "records": group_records,
        })

    safety_critical = payload.get("declared_use") == "safety_critical"
    if safety_critical:
        add_finding("SAFETY_CRITICAL_REVIEW_REQUIRED", "error",
                    "Safety-critical use is outside this Skill's decision authority and requires qualified human review.")

    findings.sort(key=lambda f: (f["code"], f["record_ids"], f["message"]))
    review_required = safety_critical or any(
        finding["severity"] in ("warning", "error") for finding in findings
    )
    has_errors = any(finding["severity"] == "error" for finding in findings)
    has_warnings = any(finding["severity"] == "warning" for finding in findings)
    status = "partial" if has_errors else ("needs_review" if review_required else "completed")

    return {
        "request_id": request_id,
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "status": status,
        "claim_groups": output_groups,
        "findings": findings,
        "human_review_required": review_required,
        "verification_status": "not_independently_verified",
        "limitations": list(LIMITATIONS),
    }
