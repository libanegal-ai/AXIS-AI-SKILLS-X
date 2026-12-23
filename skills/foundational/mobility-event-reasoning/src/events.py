"""FND-005 deterministic, read-only mobility event timeline reasoning."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Optional

SKILL_ID = "axis.foundational.mobility-event-reasoning"
SKILL_VERSION = "0.1.0"
ASSERTION_STATUSES = {
    "user_reported", "system_reported", "document_reported",
    "sensor_reported", "human_reviewed",
}
LIMITATIONS = [
    "Event content, timestamps and provenance are not independently authenticated.",
    "Chronological order does not establish causation or physical action sequence.",
    "Clock skew, timezone errors and delayed ingestion cannot be resolved automatically.",
    "No operational, safety, liability or regulatory decision is produced.",
]


def _parse_timestamp(value: Any, field: str, event_id: str) -> Optional[datetime]:
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} for event '{event_id}' must be an ISO 8601 timestamp or null")
    candidate = value.strip()
    if candidate.endswith("Z"):
        candidate = candidate[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ValueError(f"invalid {field} for event '{event_id}'") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} for event '{event_id}' must include a timezone offset")
    return parsed.astimezone(timezone.utc)


def reason_about_events(payload: Mapping[str, Any]) -> Dict[str, Any]:
    """Build a chronological timeline; do not infer causation."""
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    request_id = payload.get("request_id")
    events = payload.get("events")
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be a non-empty string")
    if not isinstance(events, list) or not events:
        raise ValueError("events must be a non-empty list")

    seen = set()
    parsed_events: List[Dict[str, Any]] = []
    untimed: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []

    def add_finding(code: str, severity: str, message: str,
                    event_ids: Optional[List[str]] = None) -> None:
        findings.append({
            "code": code, "severity": severity, "message": message,
            "event_ids": sorted(event_ids or []),
        })

    for index, event in enumerate(events):
        if not isinstance(event, Mapping):
            add_finding("INVALID_EVENT", "error",
                        f"Event at index {index} is not an object.")
            continue
        event_id = event.get("event_id")
        entity_id = event.get("entity_id")
        event_type = event.get("event_type")
        source_reference = event.get("source_reference")
        assertion_status = event.get("assertion_status")
        if not all(isinstance(v, str) and v.strip()
                   for v in (event_id, entity_id, event_type)):
            add_finding("MISSING_EVENT_IDENTIFIER", "error",
                        f"Event at index {index} lacks event_id, entity_id or event_type.")
            continue
        if event_id in seen:
            raise ValueError(f"duplicate event_id: {event_id}")
        seen.add(event_id)

        occurred = _parse_timestamp(event.get("occurred_at"), "occurred_at", event_id)
        recorded = _parse_timestamp(event.get("recorded_at"), "recorded_at", event_id)
        if not isinstance(source_reference, str) or not source_reference.strip():
            add_finding("MISSING_SOURCE_REFERENCE", "warning",
                        f"Event '{event_id}' has no source reference.", [event_id])
            source_reference = "unprovided"
        if assertion_status not in ASSERTION_STATUSES:
            add_finding("UNKNOWN_ASSERTION_STATUS", "warning",
                        f"Event '{event_id}' has an unknown assertion status.", [event_id])
            assertion_status = "unspecified"

        related = event.get("related_event_ids", [])
        if not isinstance(related, list) or any(not isinstance(ref, str) for ref in related):
            add_finding("INVALID_RELATED_EVENT_REFERENCES", "warning",
                        f"Event '{event_id}' has malformed related-event references.", [event_id])
            related = []
        clean = {
            "event_id": event_id,
            "entity_id": entity_id,
            "event_type": event_type,
            "occurred_at": occurred.isoformat().replace("+00:00", "Z") if occurred else None,
            "recorded_at": recorded.isoformat().replace("+00:00", "Z") if recorded else None,
            "source_reference": source_reference,
            "assertion_status": assertion_status,
            "related_event_ids": sorted(set(related)),
            "details": event.get("details", {}),
            "fact_status": "supplied_event_assertion_not_independently_verified",
        }
        if occurred is None:
            untimed.append(clean)
            add_finding("MISSING_OCCURRENCE_TIME", "warning",
                        f"Event '{event_id}' cannot be chronologically placed without occurred_at.", [event_id])
        else:
            parsed_events.append({"sort_time": occurred, "event": clean})
        if occurred is not None and recorded is not None and recorded < occurred:
            add_finding("RECORDED_BEFORE_OCCURRENCE", "warning",
                        f"Event '{event_id}' has recorded_at earlier than occurred_at; investigate clock or ingestion semantics.",
                        [event_id])

    known_ids = seen
    all_clean = [entry["event"] for entry in parsed_events] + untimed
    for event in all_clean:
        missing_refs = sorted(set(event["related_event_ids"]) - known_ids)
        if missing_refs:
            add_finding("UNRESOLVED_RELATED_EVENT_REFERENCE", "warning",
                        f"Event '{event['event_id']}' references event identifiers not present in this input.",
                        [event["event_id"]])

    parsed_events.sort(key=lambda entry: (entry["sort_time"], entry["event"]["entity_id"], entry["event"]["event_id"]))
    timeline = [entry["event"] for entry in parsed_events]
    safety_critical = payload.get("declared_use") == "safety_critical"
    if safety_critical:
        add_finding("SAFETY_CRITICAL_REVIEW_REQUIRED", "error",
                    "Safety-critical use is outside this Skill's decision authority and requires qualified human review.")

    findings.sort(key=lambda f: (f["code"], f["event_ids"], f["message"]))
    review_required = safety_critical or any(f["severity"] in ("warning", "error") for f in findings)
    has_errors = any(f["severity"] == "error" for f in findings)
    status = "partial" if has_errors else ("needs_review" if review_required else "completed")

    return {
        "request_id": request_id,
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "status": status,
        "timeline": timeline,
        "untimed_events": sorted(untimed, key=lambda event: event["event_id"]),
        "findings": findings,
        "human_review_required": review_required,
        "causation_assessed": False,
        "verification_status": "not_independently_verified",
        "limitations": list(LIMITATIONS),
    }
