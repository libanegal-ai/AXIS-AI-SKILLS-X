"""FND-003 deterministic, read-only mobility context structuring."""
from __future__ import annotations

from typing import Any, Dict, List, Mapping

SKILL_ID = "axis.foundational.mobility-context-understanding"
SKILL_VERSION = "0.1.0"
CATEGORIES = (
    "asset", "operational", "temporal", "geographic", "environmental",
    "task", "regulatory", "evidence", "stakeholder",
)
LIMITATIONS = [
    "Supplied context and provenance are not independently verified.",
    "Missing context is not evidence that a condition or event is absent.",
    "No domain-specific operational, safety or regulatory decision is made.",
]


def structure_context(payload: Mapping[str, Any]) -> Dict[str, Any]:
    """Group supplied context and expose missing categories without inference."""
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    request_id = payload.get("request_id")
    domain = payload.get("domain")
    items = payload.get("context_items")
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be a non-empty string")
    if not isinstance(domain, str) or not domain.strip():
        raise ValueError("domain must be a non-empty string")
    if not isinstance(items, list) or not items:
        raise ValueError("context_items must be a non-empty list")

    groups: Dict[str, List[Dict[str, Any]]] = {category: [] for category in CATEGORIES}
    findings: List[Dict[str, Any]] = []

    def finding(code: str, severity: str, message: str, category: Any = None) -> None:
        findings.append({
            "code": code,
            "severity": severity,
            "message": message,
            "category": category if isinstance(category, str) else None,
        })

    for index, item in enumerate(items):
        if not isinstance(item, Mapping):
            finding("INVALID_CONTEXT_ITEM", "error",
                    f"Context item at index {index} is not an object.")
            continue
        category = item.get("category")
        key = item.get("key")
        source_reference = item.get("source_reference")
        assertion_status = item.get("assertion_status")
        if category not in CATEGORIES:
            finding("UNSUPPORTED_CONTEXT_CATEGORY", "warning",
                    f"Context item at index {index} has an unsupported category.")
            continue
        if not isinstance(key, str) or not key.strip():
            finding("MISSING_CONTEXT_KEY", "error",
                    f"Context item at index {index} has no valid key.", category)
            continue
        if not isinstance(source_reference, str) or not source_reference.strip():
            finding("MISSING_SOURCE_REFERENCE", "warning",
                    f"Context item '{key}' has no source reference.", category)
            source_reference = "unprovided"
        if assertion_status not in (
            "user_reported", "system_reported", "document_reported",
            "sensor_reported", "human_reviewed",
        ):
            finding("INVALID_ASSERTION_STATUS", "warning",
                    f"Context item '{key}' has no recognised assertion status.", category)
            assertion_status = "unspecified"

        groups[category].append({
            "key": key,
            "value": item.get("value"),
            "source_reference": source_reference,
            "assertion_status": assertion_status,
            "fact_status": "supplied_assertion_not_independently_verified",
            "observed_at": item.get("observed_at"),
            "valid_until": item.get("valid_until"),
        })

    required = payload.get("required_categories", [])
    if not isinstance(required, list):
        finding("INVALID_REQUIRED_CATEGORIES", "warning",
                "required_categories must be an array.")
        required = []
    required = sorted(set(category for category in required if category in CATEGORIES))
    present = {category for category, values in groups.items() if values}
    missing = sorted(set(required) - present)
    for category in missing:
        finding("MISSING_CONTEXT_CATEGORY", "info",
                f"Required context category '{category}' was not supplied.", category)

    safety_critical = payload.get("declared_use") == "safety_critical"
    if safety_critical:
        finding("SAFETY_CRITICAL_USE_REVIEW", "error",
                "Safety-critical use is outside this Skill's decision authority and requires qualified human review.")

    findings.sort(key=lambda f: (f["code"], f["category"] or "", f["message"]))
    review_required = safety_critical or any(
        f["severity"] in ("warning", "error") for f in findings
    )
    has_errors = any(f["severity"] == "error" for f in findings)
    has_warnings = any(f["severity"] == "warning" for f in findings)
    status = "partial" if has_errors else ("needs_review" if review_required else "completed")

    # Omit empty groups to keep the result concise and avoid implying their absence is a negative fact.
    nonempty_groups = {key: groups[key] for key in CATEGORIES if groups[key]}
    return {
        "request_id": request_id,
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "domain": domain,
        "status": status,
        "context_groups": nonempty_groups,
        "missing_categories": missing,
        "findings": findings,
        "human_review_required": review_required,
        "verification_status": "not_independently_verified",
        "limitations": list(LIMITATIONS),
    }
