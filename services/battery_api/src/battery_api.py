"""Framework-neutral Battery & Energy API. Authentication and storage are host injected."""
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Callable,Mapping,Any
from dataclasses import dataclass
@dataclass(frozen=True)
class TenantContext:
 tenant_id:str
 actor_id:str
 permissions:frozenset[str]
 request_id:str
 def validate(self):
  if not all(isinstance(x,str) and x.strip() for x in (self.tenant_id,self.actor_id,self.request_id)): raise ValueError("trusted context fields required")
  if not isinstance(self.permissions,frozenset): raise ValueError("permissions must be frozenset")
_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
@dataclass(frozen=True)
class BatteryPrincipal:
 tenant_id:str
 actor_id:str
 permissions:frozenset[str]
@dataclass(frozen=True)
class Response:
 status:int
 body:Mapping[str,Any]
 headers:Mapping[str,str]
class BatteryAPI:
 def __init__(self,*,repository,service,authenticate:Callable):
  if not callable(authenticate): raise TypeError("trusted authentication callback required")
  self.repository=repository; self.service=service; self.authenticate=authenticate
 def dispatch(self,*,bearer_token,requested_tenant,method,path,body=None,query=None,request_id="request-1"):
  if not isinstance(bearer_token,str) or not bearer_token: return self._r(401,{"error":"authentication_required"},request_id)
  try: p=self.authenticate(bearer_token,requested_tenant,request_id)
  except Exception: return self._r(401,{"error":"authentication_or_membership_rejected"},request_id)
  if not isinstance(p,BatteryPrincipal) or p.tenant_id!=requested_tenant: return self._r(401,{"error":"invalid_authenticated_context"},request_id)
  if not isinstance(p.permissions,frozenset): return self._r(401,{"error":"invalid_permissions"},request_id)
  b=dict(body or {}); q=dict(query or {})
  if method not in {"GET","POST","PUT"} or not isinstance(path,str) or len(path)>512: return self._r(400,{"error":"invalid_request"},request_id)
  parts=[x for x in path.split("?")[0].strip("/").split("/") if x]
  try:
   if len(parts)==5 and parts[:2]==["v1","battery"] and parts[2]=="assets" and parts[4]=="passport":
    asset=parts[3]
    if not _ID.fullmatch(asset): return self._r(400,{"error":"invalid_asset_ref"},request_id)
    if method=="GET":
     self._need(p,"battery.passport.read"); row=self.repository.passport_get(p.tenant_id,asset,actor_id=p.actor_id)
     return self._r(200,{"asset_ref":asset,"passport":row[0] if row else None},request_id)
    if method=="PUT":
     self._need(p,"battery.passport.write")
     if not isinstance(b.get("passport"),dict): return self._r(400,{"error":"passport_object_required"},request_id)
     self.repository.passport_put(p.tenant_id,p.actor_id,asset,b["passport"])
     return self._r(200,{"asset_ref":asset,"stored":True,"identity_state":"provisional"},request_id)
   if len(parts)==5 and parts[:2]==["v1","battery"] and parts[2]=="assets" and parts[4]=="evidence":
    asset=parts[3]
    if not _ID.fullmatch(asset): return self._r(400,{"error":"invalid_asset_ref"},request_id)
    if method=="GET":
     self._need(p,"battery.evidence.read"); rows=self.repository.evidence_list(p.tenant_id,asset,actor_id=p.actor_id)
     return self._r(200,{"asset_ref":asset,"evidence":self._plain(rows)},request_id)
    if method=="POST":
     self._need(p,"battery.evidence.register")
     required=("evidence_ref","evidence_type","source_ref","object_key","sha256","provenance")
     if any(k not in b for k in required): return self._r(400,{"error":"evidence_metadata_incomplete"},request_id)
     ev=self.repository.evidence_register(p.tenant_id,p.actor_id,evidence_ref=b["evidence_ref"],asset_ref=asset,evidence_type=b["evidence_type"],source_ref=b["source_ref"],object_key=b["object_key"],sha256=b["sha256"],provenance=b["provenance"],permission_ref=b.get("permission_ref"))
     return self._r(201,{"evidence_ref":ev,"status":"supplied","verification_state":"not_verified"},request_id)
   if len(parts)==7 and parts[:2]==["v1","battery"] and parts[2]=="assets" and parts[4]=="skills" and parts[6]=="execute" and method=="POST":
    asset,skill=parts[3],parts[5]
    self._need(p,"battery.skills.execute")
    if not _ID.fullmatch(asset) or not re.fullmatch(r"AX-BAT-(0[1-9]|1[0-6])",skill): return self._r(400,{"error":"invalid_asset_or_skill"},request_id)
    payload=b.get("skill_payload")
    if not isinstance(payload,dict): return self._r(400,{"error":"skill_payload_object_required"},request_id)
    refs=b.get("evidence_refs",[])
    if not isinstance(refs,list) or any(not isinstance(x,str) for x in refs): return self._r(400,{"error":"invalid_evidence_refs"},request_id)
    ctx=TenantContext(p.tenant_id,p.actor_id,p.permissions,request_id)
    out=self.service.execute(context=ctx,skill_id=skill,asset_ref=asset,input_data={"skill_payload":payload},evidence_refs=tuple(refs))
    return self._r(200,out,request_id)
   if parts==["v1","battery","regulatory-obligations"] and method=="GET":
    self._need(p,"battery.regulatory.read")
    rows=self.repository.regulatory_obligations_list(p.tenant_id,q.get("jurisdiction"),actor_id=p.actor_id)
    return self._r(200,{"obligations":self._plain(rows)},request_id)
   return self._r(404,{"error":"not_found"},request_id)
  except PermissionError: return self._r(403,{"error":"permission_denied"},request_id)
  except (ValueError,TypeError,KeyError): return self._r(400,{"error":"invalid_request_fields"},request_id)
  except Exception: return self._r(409,{"error":"operation_rejected"},request_id)
 @staticmethod
 def _need(p,permission):
  if permission not in p.permissions: raise PermissionError(permission)
 @staticmethod
 def _plain(v):
  if isinstance(v,(list,tuple)): return [BatteryAPI._plain(x) for x in v]
  if isinstance(v,dict): return {str(k):BatteryAPI._plain(x) for k,x in v.items()}
  if hasattr(v,"isoformat"): return v.isoformat()
  return v
 @staticmethod
 def _r(status,body,request_id):
  return Response(status,body,{"Content-Type":"application/json","Cache-Control":"no-store","X-Content-Type-Options":"nosniff","X-Request-ID":request_id})
