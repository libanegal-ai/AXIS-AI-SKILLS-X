"""FND-007 deterministic, read-only arithmetic scenario comparison."""
from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping

SKILL_ID = "axis.foundational.simulation-scenario-intelligence"
SKILL_VERSION = "0.1.0"
MAX_SCENARIOS = 50
LIMITATIONS = [
    "Arithmetic what-if comparison only; not a physical simulator, digital twin or forecast.",
    "Caller-supplied assumptions are not independently validated.",
    "No interactions, time dynamics, constraints, stochastic behaviour, causal mechanisms or domain physics are modelled.",
    "No confidence intervals, outcome probabilities or safety margins are calculated.",
    "Outputs are conditional illustrations, not measured facts or likely outcomes.",
]


def _finite_number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a finite number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{field} must be a finite number")
    return result


def compare_scenarios(payload: Mapping[str, Any]) -> Dict[str, Any]:
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    request_id = payload.get("request_id")
    metric = payload.get("metric")
    unit = payload.get("unit")
    use = payload.get("declared_use")
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be a non-empty string")
    if not isinstance(metric, str) or not metric.strip():
        raise ValueError("metric must be a non-empty string")
    if not isinstance(unit, str) or not unit.strip():
        raise ValueError("unit must be a non-empty string")
    if use not in {"informational", "planning", "operational_support", "safety_critical"}:
        raise ValueError("declared_use must be a supported use category")
    baseline = _finite_number(payload.get("baseline_value"), "baseline_value")
    scenarios = payload.get("scenarios")
    if not isinstance(scenarios, list) or not scenarios:
        raise ValueError("scenarios must be a non-empty list")
    if len(scenarios) > MAX_SCENARIOS:
        raise ValueError(f"at most {MAX_SCENARIOS} scenarios are allowed")

    seen = set()
    clean_inputs: List[Dict[str, Any]] = []
    for index, scenario in enumerate(scenarios):
        if not isinstance(scenario, Mapping):
            raise ValueError(f"scenario at index {index} must be an object")
        sid, label = scenario.get("scenario_id"), scenario.get("label")
        if not isinstance(sid, str) or not sid.strip():
            raise ValueError(f"scenario at index {index} requires scenario_id")
        if sid in seen:
            raise ValueError(f"duplicate scenario_id: {sid}")
        seen.add(sid)
        if not isinstance(label, str) or not label.strip():
            raise ValueError(f"scenario '{sid}' requires a label")
        multiplier = _finite_number(scenario.get("multiplier"), f"{sid}.multiplier")
        delta = _finite_number(scenario.get("additive_delta"), f"{sid}.additive_delta")
        if multiplier < 0:
            raise ValueError(f"{sid}.multiplier must be zero or greater")
        assumptions = scenario.get("assumptions")
        if not isinstance(assumptions, list) or len(assumptions) > 30 or any(
            not isinstance(a, str) or not a.strip() for a in assumptions
        ):
            raise ValueError(f"{sid}.assumptions must be a list of up to 30 non-empty strings")
        clean_inputs.append({
            "scenario_id": sid, "label": label, "multiplier": multiplier,
            "additive_delta": delta, "assumptions": list(assumptions),
        })

    if use == "safety_critical":
        return {
            "request_id": request_id, "skill_id": SKILL_ID, "skill_version": SKILL_VERSION,
            "status": "blocked", "metric": metric, "unit": unit,
            "baseline_value": baseline, "results": [],
            "human_review_required": True,
            "model_status": "deterministic_arithmetic_scenario_calculator_not_physical_simulation",
            "interpretation": "Scenario calculation blocked because safety-critical use is outside this Skill's authority.",
            "limitations": list(LIMITATIONS),
        }

    results = []
    for scenario in clean_inputs:
        value = baseline * scenario["multiplier"] + scenario["additive_delta"]
        if not math.isfinite(value):
            raise ValueError(f"{scenario['scenario_id']} result exceeds finite numeric range")
        difference = value - baseline
        if not math.isfinite(difference):
            raise ValueError(f"{scenario['scenario_id']} difference exceeds finite numeric range")
        percent = (difference / abs(baseline) * 100.0) if baseline != 0 else None
        if percent is not None and not math.isfinite(percent):
            raise ValueError(f"{scenario['scenario_id']} percentage difference exceeds finite numeric range")
        results.append({
            **scenario,
            "scenario_value": value,
            "absolute_difference": difference,
            "percentage_difference": percent,
            "result_status": "conditional_arithmetic_result_not_prediction",
        })

    return {
        "request_id": request_id, "skill_id": SKILL_ID, "skill_version": SKILL_VERSION,
        "status": "completed", "metric": metric, "unit": unit,
        "baseline_value": baseline, "results": results,
        "human_review_required": True,
        "model_status": "deterministic_arithmetic_scenario_calculator_not_physical_simulation",
        "interpretation": "Results are arithmetic comparisons conditional only on the caller-supplied baseline and assumptions; they are not predictions or measured outcomes.",
        "limitations": list(LIMITATIONS),
    }
