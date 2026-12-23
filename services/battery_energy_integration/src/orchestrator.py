"""Tenant-scoped orchestration contract for AXIS Battery & Energy Skills."""
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Mapping, Any

SKILLS = {
    "AX-BAT-01": "skills/battery-energy/battery-identity-digital-passport",
    "AX-BAT-02": "skills/battery-energy/battery-data-ingestion-normalisation",
    "AX-BAT-03": "skills/battery-energy/battery-data-quality-evidence-assessment",
    "AX-BAT-04": "skills/battery-energy/battery-condition-intelligence",
    "AX-BAT-05": "skills/battery-energy/battery-degradation-remaining-life",
    "AX-BAT-06": "skills/battery-energy/battery-diagnostic-fault-triage",
    "AX-BAT-07": "skills/battery-energy/battery-thermal-context-risk-escalation",
    "AX-BAT-08": "skills/battery-energy/battery-charging-energy-performance",
    "AX-BAT-09": "skills/battery-energy/battery-compatibility-configuration-assessment",
    "AX-BAT-10": "skills/battery-energy/battery-testing-workflow-evidence-management",
    "AX-BAT-11": "skills/battery-energy/battery-service-lifecycle-record-intelligence",
    "AX-BAT-12": "skills/battery-energy/battery-incident-recall-safety-notice-triage",
    "AX-BAT-13": "skills/battery-energy/battery-warranty-insurance-evidence-preparation",
    "AX-BAT-14": "skills/battery-energy/battery-valuation-residual-value-analysis",
    "AX-BAT-15": "skills/battery-energy/battery-second-life-recycling-pathway-assessment",
    "AX-BAT-16": "skills/battery-energy/battery-compliance-carbon-sustainability-evidence",
}
ALLOWED_OUTPUT_STATES = {"INFORMATIONAL","ESTIMATED","PREDICTIVE","RECOMMENDATION","EVIDENCE_REFERENCED","HUMAN_REVIEW_REQUIRED","BLOCKED"}

@dataclass(frozen=True)
class TenantContext:
    tenant_id: str
    actor_id: str
    permissions: frozenset[str]
    request_id: str
    def validate(self):
        for k,v in (("tenant_id",self.tenant_id),("actor_id",self.actor_id),("request_id",self.request_id)):
            if not isinstance(v,str) or not v.strip(): raise ValueError(k+" required")
        if not isinstance(self.permissions,frozenset): raise ValueError("permissions must be frozenset")

@dataclass(frozen=True)
class SkillResult:
    skill_id: str
    tenant_id: str
    asset_ref: str
    output_state: str
    payload: Mapping[str,Any]
    evidence_refs: tuple = ()
    verification_state: str = "not_verified"
    human_review_required: bool = True

class BatteryEnergyOrchestrator:
    """Runs host-injected adapters only; it never executes arbitrary package code."""
    def __init__(self, adapters: Mapping[str,Callable], audit_append: Callable, evidence_authorise: Callable):
        if set(adapters)-set(SKILLS): raise ValueError("unregistered skill adapter")
        self.adapters=dict(adapters); self.audit_append=audit_append; self.evidence_authorise=evidence_authorise

    def execute(self, *, context, skill_id, asset_ref, input_data, evidence_refs=()):
        context.validate()
        if "battery.skills.execute" not in context.permissions: raise PermissionError("execute permission required")
        if skill_id not in SKILLS: raise ValueError("unknown skill_id")
        if skill_id not in self.adapters: raise RuntimeError("skill adapter is not installed")
        if not isinstance(asset_ref,str) or not asset_ref.strip(): raise ValueError("asset_ref required")
        if not isinstance(input_data,Mapping): raise ValueError("input_data must be a mapping")
        if not isinstance(evidence_refs,tuple) or any(not isinstance(x,str) or not x for x in evidence_refs): raise ValueError("invalid evidence_refs")
        if len(set(evidence_refs))!=len(evidence_refs): raise ValueError("duplicate evidence_refs")
        for ref in evidence_refs:
            if not self.evidence_authorise(context.tenant_id,context.actor_id,ref): raise PermissionError("evidence reference unavailable or unauthorised")
        envelope={"tenant_id":context.tenant_id,"actor_id":context.actor_id,"request_id":context.request_id,"asset_ref":asset_ref,"input":dict(input_data),"evidence_refs":list(evidence_refs)}
        self.audit_append({"event_type":"battery_skill.execution_requested","tenant_id":context.tenant_id,"actor_id":context.actor_id,"request_id":context.request_id,"skill_id":skill_id,"asset_ref":asset_ref,"evidence_refs":list(evidence_refs),"occurred_at":datetime.now(timezone.utc).isoformat()})
        result=self.adapters[skill_id](envelope)
        if not isinstance(result,SkillResult): raise TypeError("adapter must return SkillResult")
        if result.skill_id!=skill_id or result.tenant_id!=context.tenant_id or result.asset_ref!=asset_ref: raise PermissionError("adapter result scope mismatch")
        if result.output_state not in ALLOWED_OUTPUT_STATES: raise ValueError("invalid output_state; human approval is a separate host workflow")
        if result.verification_state!="not_verified": raise ValueError("reference integration cannot assert evidence verification")
        if result.human_review_required is not True: raise ValueError("human review must remain required")
        if not isinstance(result.evidence_refs,tuple): raise ValueError("result evidence_refs must be tuple")
        for ref in result.evidence_refs:
            if not self.evidence_authorise(context.tenant_id,context.actor_id,ref): raise PermissionError("adapter returned unauthorised evidence")
        self.audit_append({"event_type":"battery_skill.execution_completed","tenant_id":context.tenant_id,"actor_id":context.actor_id,"request_id":context.request_id,"skill_id":skill_id,"asset_ref":asset_ref,"output_state":result.output_state,"verification_state":"not_verified","human_review_required":True,"occurred_at":datetime.now(timezone.utc).isoformat()})
        return result
