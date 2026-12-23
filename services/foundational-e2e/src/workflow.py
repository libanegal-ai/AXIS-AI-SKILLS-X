"""AXIS Foundational 10 end-to-end mobility evidence workflow.

The host injects the ten reviewed Skill callables. This module performs explicit,
versioned input adaptation and sequential orchestration; it does not dynamically
load code, access networks, persist data, authenticate users or sandbox handlers.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Mapping

from pipeline import run_pipeline

SKILL_ORDER = [
    "axis.foundational.mobility-data-interpretation",
    "axis.foundational.universal-asset-identity",
    "axis.foundational.mobility-context-understanding",
    "axis.foundational.multi-source-evidence-analysis",
    "axis.foundational.mobility-event-reasoning",
    "axis.foundational.predictive-intelligence",
    "axis.foundational.simulation-scenario-intelligence",
    "axis.foundational.human-approval-escalation",
    "axis.foundational.cross-system-interoperability",
    "axis.foundational.explainable-mobility-decision-support",
]

REQUIRED_CASE_KEYS = {
    "request_id", "domain", "mobility_records", "asset_records",
    "context_items", "required_context_categories", "evidence_records",
    "events", "prediction", "scenario", "approval_requests",
    "interoperability",
}


def _validate_case(case: Mapping[str, Any]) -> None:
    if not isinstance(case, Mapping):
        raise TypeError("case must be an object")
    missing = sorted(REQUIRED_CASE_KEYS - set(case))
    if missing:
        raise ValueError(f"case is missing required sections: {', '.join(missing)}")
    request_id = case.get("request_id")
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be a non-empty string")
    domain = case.get("domain")
    if domain not in {
        "road_electric_mobility", "aviation", "maritime", "railway",
        "heavy_equipment", "public_transport", "micromobility",
    }:
        raise ValueError("domain is not a supported AXIS mobility domain")
    for key in (
        "mobility_records", "asset_records", "context_items",
        "evidence_records", "events", "approval_requests",
    ):
        if not isinstance(case.get(key), list) or not case[key]:
            raise ValueError(f"{key} must be a non-empty list")
    if not isinstance(case.get("prediction"), Mapping):
        raise ValueError("prediction must be an object")
    if not isinstance(case.get("scenario"), Mapping):
        raise ValueError("scenario must be an object")
    if not isinstance(case.get("interoperability"), Mapping):
        raise ValueError("interoperability must be an object")


def build_skill_handlers(
    skill_functions: Mapping[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]],
    approval_authorizer: Callable[[Mapping[str, Any]], bool] | None = None,
) -> Dict[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]]:
    """Build explicit adapters around host-injected Foundational Skill functions."""
    if not isinstance(skill_functions, Mapping):
        raise TypeError("skill_functions must be a mapping")
    missing = [skill_id for skill_id in SKILL_ORDER if not callable(skill_functions.get(skill_id))]
    if missing:
        raise ValueError("missing callable Skill handlers: " + ", ".join(missing))

    state: Dict[str, Dict[str, Any]] = {}

    def call(skill_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        result = skill_functions[skill_id](payload)
        if not isinstance(result, Mapping):
            raise TypeError("Skill output must be an object")
        output = dict(result)
        if output.get("skill_id") != skill_id:
            raise ValueError("Skill output identity does not match the registered handler")
        state[skill_id] = output
        return output

    def adapter(skill_id: str, build_input: Callable[[Mapping[str, Any]], Dict[str, Any]]):
        def handle(step_input: Mapping[str, Any]) -> Mapping[str, Any]:
            case = step_input["case"]
            result = call(skill_id, build_input(case))
            return {
                "skill_id": skill_id,
                "skill_result": result,
                "human_review_required": result.get("human_review_required") is True,
            }
        return handle

    handlers: Dict[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]] = {
        SKILL_ORDER[0]: adapter(SKILL_ORDER[0], lambda c: {
            "request_id": c["request_id"], "domain": c["domain"],
            "records": c["mobility_records"],
            **dict(c.get("data_interpretation_options", {})),
        }),
        SKILL_ORDER[1]: adapter(SKILL_ORDER[1], lambda c: {
            "request_id": c["request_id"], "domain": c["domain"],
            "asset_records": c["asset_records"],
        }),
        SKILL_ORDER[2]: adapter(SKILL_ORDER[2], lambda c: {
            "request_id": c["request_id"], "domain": c["domain"],
            "context_items": c["context_items"],
            "required_categories": c["required_context_categories"],
            "declared_use": c.get("declared_use", "informational"),
        }),
        SKILL_ORDER[3]: adapter(SKILL_ORDER[3], lambda c: {
            "request_id": c["request_id"],
            "evidence_records": c["evidence_records"],
            "declared_use": c.get("declared_use", "informational"),
        }),
        SKILL_ORDER[4]: adapter(SKILL_ORDER[4], lambda c: {
            "request_id": c["request_id"], "events": c["events"],
            "declared_use": c.get("declared_use", "informational"),
        }),
        SKILL_ORDER[5]: adapter(SKILL_ORDER[5], lambda c: {
            **dict(c["prediction"]),
            "request_id": c["request_id"],
            "declared_use": c["prediction"].get("declared_use", c.get("declared_use", "planning")),
        }),
        SKILL_ORDER[6]: adapter(SKILL_ORDER[6], lambda c: {
            **dict(c["scenario"]),
            "request_id": c["request_id"],
            "declared_use": c["scenario"].get("declared_use", c.get("declared_use", "planning")),
        }),
        SKILL_ORDER[7]: None,
        SKILL_ORDER[8]: adapter(SKILL_ORDER[8], lambda c: {
            **dict(c["interoperability"]), "request_id": c["request_id"],
        }),
    }

    def approval_adapter(step_input: Mapping[str, Any]) -> Mapping[str, Any]:
        case = step_input["case"]
        requests = case["approval_requests"]
        for item in requests:
            if not isinstance(item, Mapping):
                raise ValueError("approval request entries must be objects")
            if item.get("decision") in {"approve", "reject"}:
                if not callable(approval_authorizer) or approval_authorizer(item) is not True:
                    raise PermissionError(
                        "approve/reject requires a host-provided authorization decision; "
                        "the workflow does not authenticate approvers"
                    )
        result = call(SKILL_ORDER[7], {
            "request_id": case["request_id"], "approval_requests": requests,
        })
        return {
            "skill_id": SKILL_ORDER[7],
            "skill_result": result,
            "human_review_required": result.get("human_review_required") is True,
        }

    def explainability_adapter(step_input: Mapping[str, Any]) -> Mapping[str, Any]:
        case = step_input["case"]
        statements = []
        evidence = []
        rationale = []
        evidence_ids = []
        for record in case["evidence_records"]:
            evidence_id = record["record_id"]
            evidence_ids.append(evidence_id)
            evidence.append({
                "evidence_id": evidence_id,
                "source_label": record.get("source_reference") or "source_reference_not_provided",
                "status": "unverified",
            })
        for index, skill_id in enumerate(SKILL_ORDER[:-1], start=1):
            result = state.get(skill_id)
            if result is None:
                raise RuntimeError("upstream Skill result unavailable for explanation")
            statement_id = f"{case['request_id']}-{index:02d}"
            status = result.get("status", "status_not_returned")
            statements.append({
                "statement_id": statement_id,
                "text": (
                    f"{skill_id} returned status '{status}'. "
                    "This is a workflow execution record, not independent verification."
                ),
                "class": "INFORMATIONAL",
                "evidence_ids": list(evidence_ids),
                "uncertainty_notes": [
                    "The Skill output and caller-supplied source declarations have not been independently verified."
                ],
            })
            rationale.append({
                "rationale_id": f"RATIONALE-{index:02d}",
                "text": "Records the upstream Skill execution status without asserting its substantive result as verified.",
                "supports_statement_ids": [statement_id],
                "evidence_ids": list(evidence_ids),
            })
        result = call(SKILL_ORDER[9], {
            "request_id": case["request_id"],
            "assessment_id": f"AXIS-{case['request_id']}",
            "statements": statements,
            "evidence": evidence,
            "rationale": rationale,
            "human_review_requested": True,
        })
        return {
            "skill_id": SKILL_ORDER[9],
            "skill_result": result,
            "human_review_required": result.get("human_review_required") is True,
        }

    handlers[SKILL_ORDER[7]] = approval_adapter
    handlers[SKILL_ORDER[9]] = explainability_adapter
    return handlers


def run_mobility_evidence_workflow(
    case: Mapping[str, Any],
    skill_functions: Mapping[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]],
    approval_authorizer: Callable[[Mapping[str, Any]], bool] | None = None,
) -> Dict[str, Any]:
    """Run all ten Skills sequentially over one bounded mobility evidence case."""
    _validate_case(case)
    handlers = build_skill_handlers(skill_functions, approval_authorizer)
    steps = [
        {
            "step_id": f"fnd-{index:03d}",
            "skill_id": skill_id,
            "depends_on": [f"fnd-{prior:03d}" for prior in range(1, index)],
            "input": {"case": dict(case)},
        }
        for index, skill_id in enumerate(SKILL_ORDER, start=1)
    ]
    pipeline = run_pipeline(steps, handlers)
    completed = sum(step["status"] == "completed" for step in pipeline["steps"])
    review_required = pipeline["human_review_required"] or completed != len(SKILL_ORDER)
    if pipeline["status"] != "completed":
        status = "needs_review"
    elif review_required:
        status = "completed_with_human_review"
    else:
        status = "completed"
    return {
        "workflow_id": "axis.mobility-evidence-assessment.v1",
        "request_id": case["request_id"],
        "status": status,
        "completed_skill_count": completed,
        "expected_skill_count": len(SKILL_ORDER),
        "human_review_required": review_required,
        "steps": pipeline["steps"],
        "limitations": [
            "All Skill functions are injected by the host; this service does not dynamically load Skill code.",
            "Host must authenticate and authorise callers, isolate tenants, validate input/output JSON Schemas and persist audit evidence.",
            "Approval identity and role checks require a trusted host authorization callback; caller-supplied role strings are not authentication.",
            "Source declarations and evidence are not independently verified by this workflow.",
            "No live mobility-system connectivity, operational command, safety determination or production certification is provided.",
        ],
    }
