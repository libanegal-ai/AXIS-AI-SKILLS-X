"""Application service composing Battery Skills orchestration with durable run recording."""
from __future__ import annotations
import uuid
from typing import Any

class BatteryEnergyService:
    def __init__(self, *, orchestrator, repository):
        if orchestrator is None or repository is None: raise TypeError("orchestrator and repository required")
        self.orchestrator=orchestrator; self.repository=repository

    def execute(self, *, context, skill_id, asset_ref, input_data, evidence_refs=()):
        run_id=str(uuid.uuid4())
        result=self.orchestrator.execute(context=context,skill_id=skill_id,asset_ref=asset_ref,
                                         input_data=input_data,evidence_refs=evidence_refs)
        self.repository.skill_run_record(
            context.tenant_id,context.actor_id,run_id=run_id,request_id=context.request_id,
            asset_ref=asset_ref,skill_id=skill_id,status="completed",
            output_state=result.output_state,
            result_payload=dict(result.payload),
            evidence_refs=list(result.evidence_refs))
        return {"run_id":run_id,"skill_id":skill_id,"asset_ref":asset_ref,
                "output_state":result.output_state,"verification_state":"not_verified",
                "human_review_required":True,"result":dict(result.payload)}
