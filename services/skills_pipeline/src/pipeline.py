"""Composed AXIS Skills policy-to-runtime execution pipeline.

The pipeline derives requested scopes/data classes from the tenant-scoped,
immutable registry manifest; callers cannot understate those requirements.
"""
from __future__ import annotations
from typing import Any, Callable, Mapping
from policy_engine import SkillPolicyEngine, SkillPolicyError
from execution_engine import SkillExecutionEngine, SkillExecutionError
from manifest_validator import SkillManifestValidator, ManifestValidationError

class SkillPipelineError(RuntimeError):
    """The policy-to-runtime execution pipeline rejected the request."""

class SkillExecutionPipeline:
    def __init__(self, *, registry_get: Callable, manifest_validator: SkillManifestValidator,
                 policy_engine: SkillPolicyEngine, runtime: SkillExecutionEngine):
        if not callable(registry_get): raise TypeError("trusted registry_get adapter is required")
        if not isinstance(manifest_validator, SkillManifestValidator): raise TypeError("canonical manifest validator required")
        if not isinstance(policy_engine, SkillPolicyEngine): raise TypeError("SkillPolicyEngine required")
        if not isinstance(runtime, SkillExecutionEngine): raise TypeError("SkillExecutionEngine required")
        self.registry_get,self.validator,self.policy,self.runtime=registry_get,manifest_validator,policy_engine,runtime

    def execute(self, *, principal: Any, now: int, skill_id: str, skill_version: str,
                input_payload: Any, idempotency_key: str,
                estimated_cost_minor: int=0, currency: str="GBP",
                approval_reference: str | None=None) -> dict[str,Any]:
        tenant=getattr(principal,"tenant_id",None)
        try: record=self.registry_get(tenant,skill_id,skill_version)
        except Exception as exc: raise SkillPipelineError("registry lookup failed before policy evaluation") from exc
        if not isinstance(record,Mapping) or record.get("tenant_id")!=tenant:
            raise SkillPipelineError("registry record missing or tenant mismatch")
        if record.get("skill_id")!=skill_id or record.get("skill_version")!=skill_version:
            raise SkillPipelineError("registry returned a different Skill version")
        if record.get("lifecycle_status")!="approved_for_testing":
            raise SkillPipelineError("only approved_for_testing Skills may enter test pipeline")
        manifest=record.get("manifest")
        try: self.validator.validate(manifest)
        except (ManifestValidationError,TypeError,KeyError) as exc:
            raise SkillPipelineError("registry manifest failed validation") from exc
        if manifest["skill"]["id"]!=skill_id or manifest["skill"]["version"]!=skill_version:
            raise SkillPipelineError("manifest identity does not match requested Skill")
        permissions=manifest["permissions"]
        try:
            decision=self.policy.evaluate(principal=principal,now=now,skill_id=skill_id,
                skill_version=skill_version,input_payload=input_payload,
                requested_scopes=list(permissions.get("scopes",[])),
                requested_data_classes=list(permissions.get("dataClasses",[])),
                estimated_cost_minor=estimated_cost_minor,currency=currency,
                approval_reference=approval_reference)
        except Exception as exc:
            raise SkillPipelineError("tenant policy denied Skill execution") from exc
        try:
            result=self.runtime.execute(principal=principal,now=now,skill_id=skill_id,
                skill_version=skill_version,input_payload=input_payload,
                idempotency_key=idempotency_key,approval_reference=approval_reference)
        except Exception as exc:
            raise SkillPipelineError("Skills Runtime rejected or failed execution") from exc
        return {"policy_decision":decision,"execution":result}
