"""Governed AXIS agent workflow catalogue and approval-gated executor.

The executor has no model autonomy, network access or implicit tool access.
Every tool call needs host authorization and a separate human approval result.
"""
from __future__ import annotations
import hashlib,json,re
from dataclasses import dataclass
from typing import Any,Callable,Mapping
class AgentWorkflowDenied(PermissionError): pass
@dataclass(frozen=True)
class WorkflowStep:
 step_id:str
 tool_scope:str
 purpose:str
 approval_required:bool=True
@dataclass(frozen=True)
class AgentWorkflow:
 agent_id:str
 workflow_id:str
 steps:tuple[WorkflowStep,...]
 read_only:bool=True
 human_approval_required:bool=True
# Scope names are proposals only; host authorization is mandatory at invocation.
_DEFS={
"data-collection":("connector.read","Collect approved source data"),
"data-quality":("evidence.read","Validate data quality and provenance"),
"identity":("asset.read","Resolve declared asset identity"),
"diagnostic-orchestration":("skills.invoke","Coordinate approved diagnostic Skills"),
"health-assessment":("evidence.read","Assess supplied health evidence"),
"predictive-intelligence":("models.evaluate","Run approved predictive analysis"),
"safety-escalation":("safety.case.create","Create a human-review case"),
"compliance-monitoring":("compliance.evidence.read","Map requirements to evidence"),
"evidence-management":("evidence.read","Manage evidence references"),
"testing-workflow":("testing.plan.read","Coordinate test evidence"),
"marketplace-operations":("marketplace.case.read","Review listing and publisher cases"),
"enterprise-integration":("connector.read","Coordinate approved integration evidence"),
"lifecycle-management":("asset.lifecycle.read","Review lifecycle evidence"),
"customer-support":("support.knowledge.read","Retrieve tenant-approved support knowledge"),
"reporting-analytics":("analytics.read","Prepare traceable reports"),
"ai-governance-audit":("governance.audit.read","Review governance evidence")}
WORKFLOWS=tuple(AgentWorkflow("axis.agent."+k,"axis.workflow."+k,(WorkflowStep("step-1",scope,purpose),)) for k,(scope,purpose) in _DEFS.items())
def validate_workflows():
 ids=[w.agent_id for w in WORKFLOWS]
 if len(ids)!=16 or len(set(ids))!=16: raise ValueError("exactly 16 unique agent workflows required")
 if any(not w.human_approval_required or not w.read_only or any(not s.approval_required for s in w.steps) for w in WORKFLOWS):
  raise ValueError("all initial agent workflows must be read-only and human-approved")
 return True
def list_workflows(): validate_workflows(); return WORKFLOWS
class GovernedAgentExecutor:
 def __init__(self,*,authorize_tool:Callable,approval_check:Callable,dispatch_tool:Callable,
              idempotency_get:Callable,commit_result_audit:Callable):
  if not all(callable(x) for x in (authorize_tool,approval_check,dispatch_tool,idempotency_get,commit_result_audit)):
   raise ValueError("all governed executor adapters are required")
  self.authorize_tool=authorize_tool;self.approval_check=approval_check;self.dispatch_tool=dispatch_tool
  self.idempotency_get=idempotency_get;self.commit_result_audit=commit_result_audit
 def execute_step(self,*,agent_id,tenant_id,actor_id,workflow_id,step_id,idempotency_key,
                  approval_ref,tool_input):
  wf=next((w for w in WORKFLOWS if w.agent_id==agent_id and w.workflow_id==workflow_id),None)
  if wf is None: raise AgentWorkflowDenied("agent workflow not registered")
  step=next((s for s in wf.steps if s.step_id==step_id),None)
  if step is None: raise AgentWorkflowDenied("workflow step not registered")
  for name,val in (("tenant_id",tenant_id),("actor_id",actor_id),("idempotency_key",idempotency_key)):
   if not isinstance(val,str) or not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}",val): raise AgentWorkflowDenied("invalid "+name)
  if not isinstance(tool_input,Mapping) or len(json.dumps(tool_input,default=str).encode())>65536: raise AgentWorkflowDenied("tool input invalid or too large")
  digest=hashlib.sha256(json.dumps(tool_input,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
  prior=self.idempotency_get(tenant_id,actor_id,idempotency_key)
  if prior is not None:
   if prior.get("input_sha256")!=digest: raise AgentWorkflowDenied("idempotency key reused with different input")
   return prior
  if self.authorize_tool(tenant_id,actor_id,agent_id,step.tool_scope) is not True: raise AgentWorkflowDenied("tool scope denied by host policy")
  if not isinstance(approval_ref,str) or not approval_ref or self.approval_check(tenant_id,actor_id,agent_id,workflow_id,step_id,approval_ref,digest) is not True:
   raise AgentWorkflowDenied("valid human approval bound to this exact input is required")
  result=self.dispatch_tool(step.tool_scope,tenant_id,actor_id,tool_input)
  if not isinstance(result,Mapping): raise AgentWorkflowDenied("tool returned invalid result")
  record={"tenant_id":tenant_id,"actor_id":actor_id,"agent_id":agent_id,"workflow_id":workflow_id,
          "step_id":step_id,"idempotency_key":idempotency_key,"input_sha256":digest,
          "approval_ref":approval_ref,"result":dict(result)}
  if self.commit_result_audit(record) is not True: raise AgentWorkflowDenied("durable result and audit commit failed")
  return record
