"""Minimal dependency-free Python client for the AXIS Developer API contract.

Transport is injected by the integrating application; this module makes no
network requests and stores no credentials.
"""
from dataclasses import dataclass
from typing import Any, Callable, Mapping
@dataclass(frozen=True)
class AXISResult:
 status:int
 body:Mapping[str,Any]
class AXISClient:
 def __init__(self,*,transport:Callable[[str,str,Mapping[str,str],Mapping[str,Any]],AXISResult],base_url:str,token_provider:Callable[[],str]):
  if not base_url.startswith("https://"): raise ValueError("AXIS API base URL must use HTTPS")
  if not callable(transport) or not callable(token_provider): raise ValueError("transport and token provider required")
  self.transport=transport;self.base_url=base_url.rstrip("/");self.token_provider=token_provider
 def execute_skill(self,*,tenant_id:str,skill_id:str,version:str,idempotency_key:str,payload:Mapping[str,Any])->AXISResult:
  if not all(isinstance(x,str) and x for x in (tenant_id,skill_id,version,idempotency_key)): raise ValueError("required execution identifiers missing")
  headers={"Authorization":"Bearer "+self.token_provider(),"X-AXIS-Tenant-ID":tenant_id,"Idempotency-Key":idempotency_key,"Content-Type":"application/json"}
  return self.transport("POST",self.base_url+"/skills/"+skill_id+"/"+version+"/executions",headers,payload)
