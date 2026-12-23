"""Human-reviewed maintenance work-package planning for road vehicles.

This module organises supplied diagnostic/maintenance signals and service
history into a draft review package. It does not authorise repairs or dispatch.
"""
from __future__ import annotations
import hashlib, json, re, uuid
from datetime import datetime
from typing import Any, Mapping
from authorization import AuthorizationRequest, authorize

ENGINE_VERSION = "0.1.0"
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_PRIORITIES = {"routine", "planned", "prompt_review"}
_STATUSES = {"open", "in_progress", "completed", "cancelled", "unknown"}

class MaintenanceWorkflowError(ValueError):
    pass

def _id(value, field):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise MaintenanceWorkflowError("invalid " + field)
    return value

def _text(value, field, limit=500):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise MaintenanceWorkflowError(field + " must be non-empty text (max " + str(limit) + ")")
    return value.strip()

def _timestamp(value, field):
    raw = _text(value, field, 64)
    try: parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError: raise MaintenanceWorkflowError(field + " must be ISO-8601") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise MaintenanceWorkflowError(field + " must include a timezone")
    return parsed

def _tenant(principal):
    try:
        tenant = str(uuid.UUID(principal.tenant_id))
        account = str(uuid.UUID(principal.account_id))
    except (AttributeError, TypeError, ValueError):
        raise MaintenanceWorkflowError("authenticated principal requires UUID tenant_id and account_id") from None
    if getattr(principal.context, "tenant_id", None) != tenant or getattr(principal.context, "actor_id", None) != account:
        raise MaintenanceWorkflowError("authenticated principal context does not match principal identity")
    return tenant

def _digest(value):
    try: raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    except (TypeError, ValueError): raise MaintenanceWorkflowError("input must be finite JSON-compatible data") from None
    return hashlib.sha256(raw).hexdigest()

class RoadVehicleMaintenanceWorkflowEngine:
    """Create draft human-review work packages from explicitly supplied evidence."""
    def create_draft(self, *, principal: Any, now: int, asset_ref: str,
                     work_package_ref: str, diagnostic_result: Mapping[str, Any],
                     maintenance_result: Mapping[str, Any], service_history: list[Mapping[str, Any]],
                     service_policy_pack: Mapping[str, Any]) -> dict[str, Any]:
        tenant = _tenant(principal)
        authorize(principal, AuthorizationRequest(action="road.maintenance.workflow.create",
            resource_tenant_id=tenant, required_permission="road.maintenance.workflow.create",
            data_classification="internal", environment=principal.context.environment), now=now)
        asset = _id(asset_ref, "asset_ref")
        package = _id(work_package_ref, "work_package_ref")
        for name, result in (("diagnostic_result", diagnostic_result), ("maintenance_result", maintenance_result)):
            if not isinstance(result, Mapping) or result.get("tenant_id") != tenant or result.get("asset_ref") != asset:
                raise MaintenanceWorkflowError(name + " tenant/asset binding mismatch")
        if not isinstance(service_history, list) or len(service_history) > 2000:
            raise MaintenanceWorkflowError("service_history must be a list of at most 2000 entries")
        if not isinstance(service_policy_pack, Mapping) or set(service_policy_pack) != {"policy_pack_ref", "version", "approval_status", "task_definitions"}:
            raise MaintenanceWorkflowError("service_policy_pack has invalid shape")
        policy_ref = _id(service_policy_pack["policy_pack_ref"], "policy_pack_ref")
        policy_version = _id(service_policy_pack["version"], "policy_pack version")
        approval = service_policy_pack["approval_status"]
        if approval not in {"caller_declared_approved", "draft"}:
            raise MaintenanceWorkflowError("approval_status must be caller_declared_approved or draft")
        definitions = service_policy_pack["task_definitions"]
        if not isinstance(definitions, list) or len(definitions) > 200:
            raise MaintenanceWorkflowError("task_definitions must be a list of at most 200")
        tasks_by_code = {}
        required = {"task_code", "title", "description", "trigger_codes", "priority", "required_evidence"}
        for index, definition in enumerate(definitions):
            if not isinstance(definition, Mapping) or set(definition) != required:
                raise MaintenanceWorkflowError("task definition " + str(index) + " has invalid shape")
            code = _id(definition["task_code"], "task_code")
            title = _text(definition["title"], "task title", 120)
            description = _text(definition["description"], "task description", 1000)
            triggers = definition["trigger_codes"]
            evidence = definition["required_evidence"]
            if not isinstance(triggers, list) or not triggers or len(triggers) > 50:
                raise MaintenanceWorkflowError("trigger_codes must be a non-empty list")
            if any(not isinstance(x, str) or not _ID.fullmatch(x) for x in triggers):
                raise MaintenanceWorkflowError("invalid trigger code")
            if len(set(triggers)) != len(triggers): raise MaintenanceWorkflowError("duplicate trigger code")
            if definition["priority"] not in _PRIORITIES: raise MaintenanceWorkflowError("unsupported priority")
            if not isinstance(evidence, list) or len(evidence) > 50 or any(not isinstance(x, str) or not x.strip() or len(x) > 200 for x in evidence):
                raise MaintenanceWorkflowError("required_evidence must be a list of concise text items")
            if code in tasks_by_code: raise MaintenanceWorkflowError("duplicate task_code")
            tasks_by_code[code] = {**definition, "title": title, "description": description}
        history = []
        for index, item in enumerate(service_history):
            if not isinstance(item, Mapping) or set(item) != {"service_ref", "task_code", "status", "completed_at", "source_ref"}:
                raise MaintenanceWorkflowError("service history entry " + str(index) + " has invalid shape")
            row = {"service_ref": _id(item["service_ref"], "service_ref"),
                   "task_code": _id(item["task_code"], "service history task_code"),
                   "status": item["status"], "completed_at": None,
                   "source_ref": _text(item["source_ref"], "service history source_ref", 256)}
            if row["status"] not in _STATUSES: raise MaintenanceWorkflowError("unsupported service history status")
            if item["completed_at"] is not None:
                row["completed_at"] = _timestamp(item["completed_at"], "completed_at").isoformat()
            if row["status"] == "completed" and row["completed_at"] is None:
                raise MaintenanceWorkflowError("completed service record requires completed_at")
            history.append(row)
        signals = []
        findings = diagnostic_result.get("findings", [])
        trend_signals = maintenance_result.get("maintenance_review_signals", [])
        if not isinstance(findings, list) or not isinstance(trend_signals, list):
            raise MaintenanceWorkflowError("diagnostic findings and maintenance signals must be lists")
        for source, rows in (("diagnostic", findings), ("predictive_maintenance", trend_signals)):
            for index, row in enumerate(rows):
                if not isinstance(row, Mapping): raise MaintenanceWorkflowError("signal entry must be an object")
                code = row.get("code")
                if source == "diagnostic":
                    if code not in {"CONFIGURED_RANGE_REVIEW", "RULE_UNIT_MISMATCH", "UNASSESSABLE_UNIT"}:
                        raise MaintenanceWorkflowError("unsupported diagnostic finding code")
                    source_ref = row.get("rule_ref", code)
                    severity = row.get("severity", "warning")
                else:
                    if code != "CONFIGURED_TREND_REVIEW": raise MaintenanceWorkflowError("unsupported maintenance signal code")
                    source_ref = row.get("policy_ref", code)
                    severity = row.get("severity", "warning")
                signals.append({"source": source, "code": code, "source_ref": _id(source_ref, "signal source_ref"),
                                "severity": severity})
        draft_tasks = []
        for signal in signals:
            matched = [d for d in tasks_by_code.values() if signal["code"] in d["trigger_codes"]]
            if not matched:
                draft_tasks.append({"task_ref": "review-" + str(len(draft_tasks)+1),
                    "task_code": "manual_evidence_review", "title": "Manual evidence review",
                    "description": "A human reviewer must inspect the source signal and determine whether further work is appropriate.",
                    "priority": "planned", "required_evidence": ["Original diagnostic or maintenance signal", "Reviewer findings and decision"],
                    "source_signal": signal, "recent_service_context": [], "human_approval_required": True})
                continue
            for definition in matched:
                recent = [h for h in history if h["task_code"] == definition["task_code"]]
                draft_tasks.append({"task_ref": "review-" + str(len(draft_tasks)+1),
                    "task_code": definition["task_code"], "title": definition["title"],
                    "description": definition["description"], "priority": definition["priority"],
                    "required_evidence": list(definition["required_evidence"]),
                    "source_signal": signal, "recent_service_context": recent,
                    "human_approval_required": True})
        has_prompt = any(t["priority"] == "prompt_review" for t in draft_tasks)
        return {"engine_version": ENGINE_VERSION, "tenant_id": tenant, "asset_ref": asset,
            "work_package_ref": package, "status": "draft_review_required",
            "source_results": {"diagnostic_input_sha256": diagnostic_result.get("input_sha256"),
                               "maintenance_input_sha256": maintenance_result.get("input_sha256")},
            "service_policy_pack": {"policy_pack_ref": policy_ref, "version": policy_version,
                                    "approval_status": approval,
                                    "verification": "CALLER_DECLARED_NOT_INDEPENDENTLY_VERIFIED"},
            "priority_summary": "prompt_review" if has_prompt else ("planned" if draft_tasks else "no_tasks_generated"),
            "tasks": draft_tasks, "service_history_entries_considered": len(history),
            "human_approval_required": True, "automatic_dispatch": False,
            "limitations": [
                "This is a draft work package for human review, not a repair instruction or work authorisation.",
                "Service policy approval and service-history completeness/authenticity are not independently verified.",
                "Historical service entries are context only; no task is automatically suppressed as completed.",
                "No safety, roadworthiness, fault confirmation, return-to-service or regulatory compliance decision is made.",
                "No parts ordering, booking, payment, external notification, vehicle actuation or network call is performed."
            ],
            "input_sha256": _digest({"asset_ref": asset, "diagnostic_result": diagnostic_result,
                                     "maintenance_result": maintenance_result, "service_history": service_history,
                                     "service_policy_pack": service_policy_pack})}
