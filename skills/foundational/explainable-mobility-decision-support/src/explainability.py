"""FND-010 deterministic, offline explainability and evidence traceability."""
from __future__ import annotations

from typing import Any, Dict, List, Mapping

SKILL_ID = "axis.foundational.explainable-mobility-decision-support"
SKILL_VERSION = "0.1.0"
CLASSES = {"INFORMATIONAL", "ESTIMATED", "PREDICTIVE", "RECOMMENDATION", "VERIFIED", "HUMAN_APPROVED", "BLOCKED"}
EVIDENCE_STATES = {"available", "missing", "stale", "disputed", "unverified"}
LIMITATIONS = [
    "Evidence identifiers and source metadata are caller-supplied and are not authenticated.",
    "Declared epistemic classes are preserved; this Skill does not independently verify them.",
    "No model inference, calibrated confidence score, causal inference or domain risk threshold is implemented.",
    "Conflict detection uses only caller-declared conflict groups and does not discover hidden contradictions.",
    "The output is explanatory decision support, not approval, certification or an operational instruction.",
]


def _required_text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def explain_assessment(payload: Mapping[str, Any]) -> Dict[str, Any]:
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be an object")
    request_id = _required_text(payload.get("request_id"), "request_id")
    assessment_id = _required_text(payload.get("assessment_id"), "assessment_id")
    statements = payload.get("statements")
    evidence = payload.get("evidence")
    rationale = payload.get("rationale")
    conflicts = payload.get("conflict_groups", [])
    if not isinstance(statements, list) or not statements or len(statements) > 100:
        raise ValueError("statements must be a non-empty list of at most 100")
    if not isinstance(evidence, list) or len(evidence) > 200:
        raise ValueError("evidence must be a list of at most 200")
    if not isinstance(rationale, list) or len(rationale) > 100:
        raise ValueError("rationale must be a list of at most 100")
    if not isinstance(conflicts, list) or len(conflicts) > 100:
        raise ValueError("conflict_groups must be a list of at most 100")

    statement_by_id: Dict[str, Dict[str, Any]] = {}
    for item in statements:
        if not isinstance(item, Mapping):
            raise ValueError("each statement must be an object")
        sid = _required_text(item.get("statement_id"), "statement_id")
        if sid in statement_by_id:
            raise ValueError(f"duplicate statement_id: {sid}")
        _required_text(item.get("text"), f"statement {sid}.text")
        if item.get("class") not in CLASSES:
            raise ValueError(f"unsupported epistemic class for {sid}")
        refs = item.get("evidence_ids")
        if not isinstance(refs, list) or len(set(refs)) != len(refs) or any(not isinstance(x, str) or not x for x in refs):
            raise ValueError(f"statement {sid}.evidence_ids must be unique non-empty strings")
        statement_by_id[sid] = dict(item)

    evidence_by_id: Dict[str, Dict[str, Any]] = {}
    for item in evidence:
        if not isinstance(item, Mapping):
            raise ValueError("each evidence item must be an object")
        eid = _required_text(item.get("evidence_id"), "evidence_id")
        if eid in evidence_by_id:
            raise ValueError(f"duplicate evidence_id: {eid}")
        _required_text(item.get("source_label"), f"evidence {eid}.source_label")
        if item.get("status") not in EVIDENCE_STATES:
            raise ValueError(f"unsupported evidence status for {eid}")
        evidence_by_id[eid] = dict(item)

    findings: List[Dict[str, str]] = []
    trace = []
    for sid, statement in statement_by_id.items():
        refs = statement["evidence_ids"]
        statuses = []
        if not refs:
            findings.append({"code":"STATEMENT_WITHOUT_EVIDENCE","severity":"warning","message":f"Statement '{sid}' has no linked evidence reference."})
        for eid in refs:
            item = evidence_by_id.get(eid)
            if item is None:
                statuses.append("not_found")
                findings.append({"code":"EVIDENCE_REFERENCE_NOT_FOUND","severity":"error","message":f"Statement '{sid}' references unknown evidence '{eid}'."})
            else:
                statuses.append(item["status"])
                if item["status"] in {"missing", "stale", "disputed", "unverified"}:
                    findings.append({"code":"EVIDENCE_REQUIRES_REVIEW","severity":"warning","message":f"Evidence '{eid}' is marked '{item['status']}'."})
        trace.append({
            "statement_id":sid,"class":statement["class"],"text":statement["text"],
            "evidence_ids":list(refs),"evidence_statuses":statuses
        })

    rationale_ids = set()
    for item in rationale:
        if not isinstance(item, Mapping):
            raise ValueError("each rationale item must be an object")
        rid = _required_text(item.get("rationale_id"), "rationale_id")
        if rid in rationale_ids:
            raise ValueError(f"duplicate rationale_id: {rid}")
        rationale_ids.add(rid)
        _required_text(item.get("text"), f"rationale {rid}.text")
        supported = item.get("supports_statement_ids")
        refs = item.get("evidence_ids")
        if not isinstance(supported, list) or not supported or any(x not in statement_by_id for x in supported):
            raise ValueError(f"rationale {rid} references unknown or missing statement IDs")
        if not isinstance(refs, list) or any(not isinstance(x, str) or not x for x in refs):
            raise ValueError(f"rationale {rid}.evidence_ids must be a list of strings")
        for eid in refs:
            if eid not in evidence_by_id:
                findings.append({"code":"RATIONALE_EVIDENCE_NOT_FOUND","severity":"error","message":f"Rationale '{rid}' references unknown evidence '{eid}'."})
        for sid in supported:
            statement_refs = set(statement_by_id[sid]["evidence_ids"])
            if not set(refs).issubset(statement_refs):
                findings.append({"code":"RATIONALE_EVIDENCE_NOT_LINKED","severity":"warning","message":f"Rationale '{rid}' cites evidence not linked to statement '{sid}'."})

    for group in conflicts:
        if not isinstance(group, Mapping):
            raise ValueError("each conflict group must be an object")
        cid = _required_text(group.get("conflict_id"), "conflict_id")
        ids = group.get("statement_ids")
        if not isinstance(ids, list) or len(ids) < 2 or any(sid not in statement_by_id for sid in ids):
            raise ValueError(f"conflict group {cid} must reference at least two known statements")
        findings.append({"code":"DECLARED_STATEMENT_CONFLICT","severity":"error","message":f"Conflict group '{cid}' requires human review."})

    for statement in statements:
        for note in statement.get("uncertainty_notes", []):
            _required_text(note, "uncertainty note")
        for assumption in statement.get("assumptions", []):
            _required_text(assumption, "assumption")

    known = [s["text"] for s in statements if s["class"] in {"INFORMATIONAL", "VERIFIED", "HUMAN_APPROVED"}]
    estimates = [s["text"] for s in statements if s["class"] in {"ESTIMATED", "PREDICTIVE"}]
    recommendations = [s["text"] for s in statements if s["class"] == "RECOMMENDATION"]
    blocked = [s["text"] for s in statements if s["class"] == "BLOCKED"]
    assumptions = [a for s in statements for a in s.get("assumptions", [])]
    uncertainty = [u for s in statements for u in s.get("uncertainty_notes", [])]
    uncertainty.extend(f"Evidence '{e['evidence_id']}' status is '{e['status']}'." for e in evidence if e["status"] != "available")
    uncertainty.extend(blocked)

    hard_errors = any(f["severity"] == "error" for f in findings)
    review = bool(findings) or bool(uncertainty) or bool(payload.get("human_review_requested", False))
    if hard_errors:
        status = "needs_review"
    elif findings or uncertainty:
        status = "explained_with_gaps"
    else:
        status = "explained"

    return {
        "request_id":request_id,"assessment_id":assessment_id,"skill_id":SKILL_ID,"skill_version":SKILL_VERSION,
        "status":status,
        "explanation":{
            "summary":f"Prepared a traceable explanation for assessment '{assessment_id}'. This output is not an autonomous decision.",
            "known":known,"estimates_predictions":estimates,"recommendations":recommendations,
            "assumptions":assumptions,"uncertainty":uncertainty
        },
        "statement_trace":trace,"findings":findings,"human_review_required":review,
        "decision_authority":"qualified_human_or_authorised_host_process","limitations":list(LIMITATIONS)
    }
