"""Tenant-authenticated adapter gateway for the twelve AXIS product surfaces."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any,Callable,Mapping
class SurfaceGatewayError(PermissionError): pass
@dataclass(frozen=True)
class Surface:
 surface_id:str
 title:str
 permission:str
 backend_id:str
SURFACES=(
 Surface("workspace","Universal Mobility Workspace","workspace:read","workspace_api"),
 Surface("assets","Asset Registry","assets:read","asset_registry"),
 Surface("skills","Skills Registry & Catalogue","skills:catalogue:read","skills_catalogue"),
 Surface("evidence","Evidence Vault","evidence:read","evidence_vault"),
 Surface("runtime","Skills Runtime","runtime:read","skills_runtime"),
 Surface("agents","Agent Orchestration","agents:read","agent_orchestration"),
 Surface("gcti","GCTI Trust Console","gcti:read","gcti_governance"),
 Surface("intelligence","Mobility Intelligence","intelligence:read","mobility_intelligence"),
 Surface("marketplace","Marketplace","marketplace:read","marketplace"),
 Surface("payments-finance","Payments & Finance","finance:read","payments_finance"),
 Surface("developer","Developer Platform","developer:read","developer_platform"),
 Surface("operations","Operations & Analytics","operations:read","operations_analytics"))
def validate_surface_catalogue():
 ids=[x.surface_id for x in SURFACES]
 if len(ids)!=12 or len(ids)!=len(set(ids)):raise ValueError("exactly 12 unique product surfaces required")
 if len({x.backend_id for x in SURFACES})!=12:raise ValueError("surface backend identifiers must be unique")
 return True
class ProductSurfaceGateway:
 def __init__(self,*,adapters:Mapping[str,Callable],audit:Callable):
  validate_surface_catalogue()
  if not isinstance(adapters,Mapping) or not callable(audit):raise ValueError("surface adapters and audit writer required")
  if any(not callable(v) for v in adapters.values()):raise ValueError("surface adapters must be callable")
  self.adapters=dict(adapters);self.audit=audit
 def catalogue(self):
  return [{"surface_id":s.surface_id,"title":s.title,"backend_id":s.backend_id,
           "connected":s.backend_id in self.adapters} for s in SURFACES]
 def read(self,*,surface_id:str,principal:Mapping[str,Any],query:Mapping[str,Any]):
  surface=next((x for x in SURFACES if x.surface_id==surface_id),None)
  if surface is None:raise SurfaceGatewayError("unknown product surface")
  if not isinstance(principal,Mapping):raise SurfaceGatewayError("authenticated principal required")
  tenant=principal.get("tenant_id");actor=principal.get("actor_id")
  if not isinstance(tenant,str) or not tenant or not isinstance(actor,str) or not actor:raise SurfaceGatewayError("tenant and actor context required")
  permissions=principal.get("permissions",principal.get("scopes",[]))
  if not isinstance(permissions,(list,tuple,set)) or surface.permission not in permissions:raise SurfaceGatewayError("surface permission denied")
  adapter=self.adapters.get(surface.backend_id)
  if adapter is None:raise SurfaceGatewayError("surface backend is not configured")
  if not isinstance(query,Mapping) or len(query)>32:raise SurfaceGatewayError("query invalid")
  result=adapter(tenant_id=tenant,actor_id=actor,query=dict(query))
  if not isinstance(result,Mapping):raise SurfaceGatewayError("surface backend returned invalid result")
  record={"event":"axis.surface.read","surface_id":surface_id,"backend_id":surface.backend_id,
          "tenant_id":tenant,"actor_id":actor}
  if self.audit(record) is not True:raise SurfaceGatewayError("surface audit write failed")
  return {"surface_id":surface_id,"backend_id":surface.backend_id,"data":dict(result)}
