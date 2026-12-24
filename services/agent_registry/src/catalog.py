"""Canonical AXIS 16-role agent catalogue; roles are not autonomous deployments."""
from __future__ import annotations
from dataclasses import dataclass
@dataclass(frozen=True)
class AgentRole:
 agent_id:str
 name:str
 responsibility:str
 default_tool_scopes:tuple[str,...]=()
 lifecycle_status:str="proposed"
 execution_enabled:bool=False
 human_approval_required:bool=True
_ROLES=(
("data-collection","Data Collection Agent","Collect approved data through explicitly authorised connectors."),
("data-quality","Data Quality Agent","Validate schema, freshness, completeness, consistency and provenance."),
("identity","Identity Agent","Resolve candidate asset and entity identity with confidence and conflict handling."),
("diagnostic-orchestration","Diagnostic Orchestration Agent","Coordinate approved diagnostic Skills and present evidence-backed findings."),
("health-assessment","Health Assessment Agent","Assess condition evidence and communicate uncertainty and limits."),
("predictive-intelligence","Predictive Intelligence Agent","Coordinate predictive analysis with model, data and drift controls."),
("safety-escalation","Safety Escalation Agent","Identify escalation conditions and route them to accountable humans; never actuate."),
("compliance-monitoring","Compliance Monitoring Agent","Track declared requirement/evidence mappings without issuing legal opinions."),
("evidence-management","Evidence Management Agent","Manage evidence references, lineage, integrity metadata and retention workflow."),
("testing-workflow","Testing Workflow Agent","Coordinate test planning and evidence workflow without replacing accredited labs."),
("marketplace-operations","Marketplace Operations Agent","Support governed publisher, listing, licence and moderation workflows."),
("enterprise-integration","Enterprise Integration Agent","Coordinate approved enterprise connector and schema lifecycle workflows."),
("lifecycle-management","Lifecycle Management Agent","Coordinate asset lifecycle, service, reuse and end-of-life evidence."),
("customer-support","Customer Support Agent","Provide bounded support using approved tenant-visible knowledge."),
("reporting-analytics","Reporting & Analytics Agent","Generate traceable reports and analytics with explicit data limitations."),
("ai-governance-audit","AI Governance & Audit Agent","Track model/agent inventories, policy decisions, evaluations and audit evidence."),
)
AGENTS=tuple(AgentRole("axis.agent."+r[0],r[1],r[2]) for r in _ROLES)
def validate_catalogue():
 ids=[a.agent_id for a in AGENTS]
 if len(AGENTS)!=16 or len(ids)!=len(set(ids)):raise ValueError("agent catalogue must contain 16 unique IDs")
 if any(a.default_tool_scopes or a.execution_enabled or a.lifecycle_status!="proposed" or not a.human_approval_required for a in AGENTS):
  raise ValueError("agent roles must remain non-executable until separately approved")
 return True
def list_agents():
 validate_catalogue();return AGENTS
