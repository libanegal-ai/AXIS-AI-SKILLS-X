"""Allowlisted adapters that invoke the AXIS-authored Battery Skill reference functions."""
from __future__ import annotations
import importlib.util
from pathlib import Path
from typing import Callable
from .orchestrator import SkillResult

# Fixed, reviewed allowlist: skill ID -> package source file and public function.
ADAPTER_SPECS = {
 "AX-BAT-01": ("battery-identity-digital-passport/src/identity.py", "assess_identity"),
 "AX-BAT-02": ("battery-data-ingestion-normalisation/src/ingestion.py", "normalise_payload"),
 "AX-BAT-03": ("battery-data-quality-evidence-assessment/src/quality.py", "assess_quality"),
 "AX-BAT-04": ("battery-condition-intelligence/src/condition.py", "evaluate_condition"),
 "AX-BAT-05": ("battery-degradation-remaining-life/src/degradation.py", "analyse"),
 "AX-BAT-06": ("battery-diagnostic-fault-triage/src/triage.py", "triage"),
 "AX-BAT-07": ("battery-thermal-context-risk-escalation/src/thermal.py", "assess"),
 "AX-BAT-08": ("battery-charging-energy-performance/src/charging.py", "analyse"),
 "AX-BAT-09": ("battery-compatibility-configuration-assessment/src/compatibility.py", "assess"),
 "AX-BAT-10": ("battery-testing-workflow-evidence-management/src/testing.py", "assess"),
 "AX-BAT-11": ("battery-service-lifecycle-record-intelligence/src/lifecycle.py", "assess"),
 "AX-BAT-12": ("battery-incident-recall-safety-notice-triage/src/triage.py", "triage"),
 "AX-BAT-13": ("battery-warranty-insurance-evidence-preparation/src/evidence.py", "prepare"),
 "AX-BAT-14": ("battery-valuation-residual-value-analysis/src/valuation.py", "analyse"),
 "AX-BAT-15": ("battery-second-life-recycling-pathway-assessment/src/pathways.py", "screen"),
 "AX-BAT-16": ("battery-compliance-carbon-sustainability-evidence/src/compliance.py", "screen"),
}

def build_skill_adapters(repository_root: str | Path) -> dict[str, Callable]:
    """Load only the fixed in-repository Skill modules; never load user-selected code."""
    root = Path(repository_root).resolve()
    skills_root = (root / "skills" / "battery-energy").resolve()
    adapters = {}
    for skill_id, (relative_file, function_name) in ADAPTER_SPECS.items():
        source = (skills_root / relative_file).resolve()
        if skills_root not in source.parents or not source.is_file():
            raise FileNotFoundError(f"allowlisted Skill source unavailable: {skill_id}")
        module_name = "_axis_battery_" + skill_id.lower().replace("-", "_")
        spec = importlib.util.spec_from_file_location(module_name, source)
        if spec is None or spec.loader is None:
            raise ImportError(f"cannot load allowlisted Skill: {skill_id}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        function = getattr(module, function_name, None)
        if not callable(function):
            raise AttributeError(f"public adapter function unavailable: {skill_id}")
        def adapter(envelope, *, _fn=function, _skill=skill_id):
            payload = envelope.get("input", {}).get("skill_payload")
            if not isinstance(payload, dict):
                raise ValueError("input.skill_payload must be an object")
            payload = dict(payload)
            if _skill == "AX-BAT-01":
                # Namespace is derived from trusted host tenant context, never client input.
                payload["tenant_namespace"] = envelope["tenant_id"]
            for key in ("asset_ref", "asset_reference"):
                if key in payload and payload[key] != envelope["asset_ref"]:
                    raise ValueError("skill payload asset reference differs from trusted envelope")
            result = _fn(payload)
            if not isinstance(result, dict):
                raise TypeError("Skill reference function must return an object")
            return SkillResult(
                skill_id=_skill,
                tenant_id=envelope["tenant_id"],
                asset_ref=envelope["asset_ref"],
                output_state="HUMAN_REVIEW_REQUIRED",
                payload=result,
                evidence_refs=tuple(envelope.get("evidence_refs", ())),
                verification_state="not_verified",
                human_review_required=True,
            )
        adapters[skill_id] = adapter
    if set(adapters) != set(ADAPTER_SPECS):
        raise RuntimeError("Battery Skill adapter registry is incomplete")
    return adapters
