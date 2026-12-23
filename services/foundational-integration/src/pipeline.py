"""AXIS Foundational 10 deterministic in-memory reference pipeline."""
from __future__ import annotations
from typing import Any, Callable, Dict, List, Mapping

ALLOWED_SKILLS = {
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
}


def run_pipeline(steps: List[Mapping[str, Any]], handlers: Mapping[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]]) -> Dict[str, Any]:
    """Run explicit steps sequentially; dependencies must have completed."""
    if not isinstance(steps, list) or not steps or len(steps) > 50:
        raise ValueError("steps must be a non-empty list of at most 50")
    if not isinstance(handlers, Mapping):
        raise TypeError("handlers must be a mapping")
    seen: Dict[str, str] = {}
    results: List[Dict[str, Any]] = []
    review_required = False
    for index, step in enumerate(steps):
        if not isinstance(step, Mapping):
            raise ValueError(f"step {index} must be an object")
        step_id, skill_id = step.get("step_id"), step.get("skill_id")
        dependencies, payload = step.get("depends_on", []), step.get("input")
        if not isinstance(step_id, str) or not step_id.strip():
            raise ValueError(f"step {index} requires a non-empty step_id")
        if step_id in seen:
            raise ValueError(f"duplicate step_id: {step_id}")
        if skill_id not in ALLOWED_SKILLS:
            raise ValueError(f"unregistered Foundational Skill: {skill_id}")
        if not isinstance(dependencies, list) or len(set(dependencies)) != len(dependencies):
            raise ValueError(f"step {step_id} dependencies must be a unique list")
        if any(dep not in seen for dep in dependencies):
            raise ValueError(f"step {step_id} dependencies must refer to earlier steps")
        if not isinstance(payload, Mapping):
            raise ValueError(f"step {step_id} input must be an object")
        blocked = [dep for dep in dependencies if seen[dep] != "completed"]
        if blocked:
            result = {"step_id":step_id,"skill_id":skill_id,"status":"skipped","blocked_by":blocked,"output":None,"error_type":None,"human_review_required":True}
            results.append(result); seen[step_id] = "skipped"; review_required = True
            continue
        handler = handlers.get(skill_id)
        if not callable(handler):
            result = {"step_id":step_id,"skill_id":skill_id,"status":"failed","blocked_by":[],"output":None,"error_type":"HandlerUnavailable","human_review_required":True}
            results.append(result); seen[step_id] = "failed"; review_required = True
            continue
        try:
            output = handler(dict(payload))
            if not isinstance(output, Mapping):
                raise TypeError("handler output must be a mapping")
            safe_output = dict(output)
            needs_review = safe_output.get("human_review_required") is True
            result = {"step_id":step_id,"skill_id":skill_id,"status":"completed","blocked_by":[],"output":safe_output,"error_type":None,"human_review_required":needs_review}
            results.append(result); seen[step_id] = "completed"
            review_required = review_required or needs_review
        except Exception as exc:
            # Do not expose exception messages that may contain sensitive input.
            result = {"step_id":step_id,"skill_id":skill_id,"status":"failed","blocked_by":[],"output":None,"error_type":type(exc).__name__,"human_review_required":True}
            results.append(result); seen[step_id] = "failed"; review_required = True
    status = "completed" if all(item["status"] == "completed" for item in results) else "needs_review"
    return {"pipeline_id":"axis.foundational-10.reference.v1","status":status,"steps":results,"human_review_required":review_required,"execution_mode":"sequential_in_memory_reference","limitations":["Host-provided handlers are not authenticated or sandboxed by this runner.","No automatic schema validation or cross-Skill payload transformation is performed.","No network, persistence, retries, secrets management or operational actions are implemented.","Successful handler execution is not evidence of Skill correctness, security or production readiness."]}
