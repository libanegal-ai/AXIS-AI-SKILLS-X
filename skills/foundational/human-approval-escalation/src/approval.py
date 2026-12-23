"""FND-008 deterministic in-memory human approval decision processor."""
from __future__ import annotations

from typing import Any, Dict, List, Mapping

SKILL_ID = "axis.foundational.human-approval-escalation"
SKILL_VERSION = "0.1.0"
MAX_REQUESTS = 100
LIMITATIONS = [
    "Actor identity and role assertions are not authenticated by this Skill.",
    "Role matching is exact string equality, not a live authorisation policy.",
    "Events are returned in memory and are not durably or tamper-evidently stored.",
    "Notifications, delegation, quorum, timeouts, revocation and workflow execution are not implemented.",
    "Processed decisions do not prove legal or regulatory authority.",
]


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def process_approvals(payload: Mapping[str, Any]) -> Dict[str, Any]:
    """Process caller-provided decisions; never authenticates actors or persists records."""
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    request_id = _required_text(payload.get("request_id"), "request_id")
    requests = payload.get("approval_requests")
    if not isinstance(requests, list) or not requests:
        raise ValueError("approval_requests must be a non-empty list")
    if len(requests) > MAX_REQUESTS:
        raise ValueError(f"at most {MAX_REQUESTS} approval requests are allowed")

    seen = set()
    results: List[Dict[str, Any]] = []
    for index, item in enumerate(requests):
        if not isinstance(item, Mapping):
            raise ValueError(f"approval request at index {index} must be an object")
        approval_id = _required_text(item.get("approval_id"), f"approval_requests[{index}].approval_id")
        if approval_id in seen:
            raise ValueError(f"duplicate approval_id: {approval_id}")
        seen.add(approval_id)
        action = _required_text(item.get("action"), f"{approval_id}.action")
        requester = _required_text(item.get("requester_id"), f"{approval_id}.requester_id")
        required_role = _required_text(item.get("required_role"), f"{approval_id}.required_role")
        decision = item.get("decision")
        if decision not in {"pending", "approve", "reject", "escalate"}:
            raise ValueError(f"{approval_id}.decision is unsupported")
        reason = item.get("reason", "")
        if not isinstance(reason, str) or len(reason) > 2000:
            raise ValueError(f"{approval_id}.reason must be a string up to 2000 characters")
        refs = item.get("evidence_references", [])
        if not isinstance(refs, list) or len(refs) > 50 or any(not isinstance(x, str) or not x.strip() for x in refs):
            raise ValueError(f"{approval_id}.evidence_references must contain up to 50 non-empty strings")

        status = "pending"
        event_type = "approval.request.pending"
        message = "No decision supplied; approval remains pending."
        if decision in {"approve", "reject"}:
            approver = item.get("approver_id")
            approver_role = item.get("approver_role")
            if not isinstance(approver, str) or not approver.strip() or not isinstance(approver_role, str) or not approver_role.strip():
                status, event_type = "blocked", "approval.request.blocked"
                message = "Approver identity and role are required; decision not accepted."
            elif approver == requester:
                status, event_type = "blocked", "approval.request.blocked"
                message = "Requester cannot approve or reject their own request under maker-checker separation."
            elif approver_role != required_role:
                status, event_type = "blocked", "approval.request.blocked"
                message = "Supplied approver role does not match the required role; decision not accepted."
            elif decision == "approve":
                status, event_type = "approved", "approval.request.approved"
                message = "Caller-supplied approval accepted subject to host authentication and authorisation."
            else:
                status, event_type = "rejected", "approval.request.rejected"
                message = "Caller-supplied rejection recorded subject to host authentication and authorisation."
        elif decision == "escalate":
            status, event_type = "escalated", "approval.request.escalated"
            message = "Escalation requested; no approval is granted."

        results.append({
            "approval_id": approval_id,
            "action": action,
            "risk_level": item.get("risk_level", "moderate"),
            "requester_id": requester,
            "required_role": required_role,
            "status": status,
            "decision_received": decision,
            "approver_id": item.get("approver_id"),
            "approver_role": item.get("approver_role"),
            "reason": reason,
            "evidence_references": list(refs),
            "events": [{
                "event_type": event_type,
                "approval_id": approval_id,
                "message": message,
                "decision_source": "caller_supplied",
            }],
            "human_review_required": status in {"pending", "escalated", "blocked"},
        })

    statuses = {r["status"] for r in results}
    if statuses == {"rejected"}:
        overall = "rejected"
    elif statuses & {"pending", "escalated", "blocked"}:
        overall = "needs_review"
    else:
        overall = "completed"

    return {
        "request_id": request_id,
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "status": overall,
        "results": results,
        "human_review_required": any(r["human_review_required"] for r in results),
        "limitations": list(LIMITATIONS),
    }
