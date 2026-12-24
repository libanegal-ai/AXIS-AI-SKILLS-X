"""AXIS Universal Mobility Protocol discovery, negotiation and async job contracts."""
from __future__ import annotations
import hashlib,json,re,uuid
from datetime import datetime,timezone
from dataclasses import dataclass,asdict
from typing import Any,Callable,Mapping
class ProtocolError(ValueError):pass
_VERSION=re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?$")
_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_TERMINAL={"succeeded","failed","cancelled"}
_TRANSITIONS={"accepted":{"running","failed","cancelled"},"running":{"succeeded","failed","cancel_requested"},
 "cancel_requested":{"cancelled","failed"},"succeeded":set(),"failed":set(),"cancelled":set()}
@dataclass(frozen=True)
class Capability:
 provider_id:str
 profile_id:str
 profile_version:str
 domains:tuple[str,...]
 operations:tuple[str,...]
 required_scope:str
 max_payload_bytes:int=1_048_576
@dataclass(frozen=True)
class MobilityJob:
 job_id:str
 tenant_id:str
 actor_id:str
 provider_id:str
 operation:str
 status:str
 idempotency_key:str
 input_sha256:str
 approval_ref:str
 result:Mapping[str,Any]|None=None
 error_code:str|None=None
def _id(v,n):
 if not isinstance(v,str) or not _ID.fullmatch(v):raise ProtocolError("invalid "+n)
 return v
def _tenant(v):
 try:return str(uuid.UUID(v))
 except (ValueError,TypeError,AttributeError):raise ProtocolError("tenant_id must be a UUID") from None
def _timestamp():
 return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")
def _version(v):
 if not isinstance(v,str) or not _VERSION.fullmatch(v):raise ProtocolError("invalid semantic version")
 return tuple(int(x) for x in v.split("-",1)[0].split("."))
def _canonical(x):
 try:s=json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 except (TypeError,ValueError):raise ProtocolError("input must be finite JSON data") from None
 if len(s.encode())>1_048_576:raise ProtocolError("protocol payload exceeds 1 MiB")
 return s
class CapabilityNegotiator:
 def __init__(self,*,capability_lookup:Callable,authorize:Callable):
  self.lookup=capability_lookup;self.authorize=authorize
 def negotiate(self,*,tenant_id,actor_id,provider_id,consumer_profiles,domains,operations):
  tenant=_tenant(tenant_id);actor=_id(actor_id,"actor id");provider=_id(provider_id,"provider id")
  if not isinstance(consumer_profiles,Mapping) or not isinstance(domains,(list,tuple)) or not isinstance(operations,(list,tuple)):
   raise ProtocolError("capability negotiation inputs invalid")
  offered=self.lookup(tenant,provider)
  if not isinstance(offered,(list,tuple)):raise ProtocolError("provider capabilities unavailable")
  candidates=[]
  for item in offered:
   if not isinstance(item,Capability):continue
   if item.provider_id!=provider:continue
   versions=consumer_profiles.get(item.profile_id,[])
   if item.profile_version not in versions:continue
   if not set(domains)&set(item.domains):continue
   common=sorted(set(operations)&set(item.operations))
   if common and self.authorize(tenant,actor,item.required_scope) is True:candidates.append((item,_version(item.profile_version),common))
  if not candidates:raise ProtocolError("no mutually authorised capability profile")
  candidates.sort(key=lambda x:x[1],reverse=True)
  cap,_,common=candidates[0]
  return {"provider_id":provider,"profile_id":cap.profile_id,"profile_version":cap.profile_version,
          "domains":sorted(set(domains)&set(cap.domains)),"operations":common,
          "required_scope":cap.required_scope,"max_payload_bytes":cap.max_payload_bytes}
class AsyncMobilityJobService:
 def __init__(self,*,capability_lookup:Callable,authorize:Callable,approval_check:Callable,
              job_get:Callable,commit_job_bundle:Callable,commit_transition_bundle:Callable):
  callbacks=(capability_lookup,authorize,approval_check,job_get,commit_job_bundle,commit_transition_bundle)
  if not all(callable(x) for x in callbacks):raise ValueError("all protocol host adapters are required")
  self.capability_lookup=capability_lookup;self.authorize=authorize;self.approval_check=approval_check
  self.job_get=job_get;self.commit_job_bundle=commit_job_bundle;self.commit_transition_bundle=commit_transition_bundle
 def create_invocation(self,*,job_id,tenant_id,actor_id,provider_id,operation,idempotency_key,
                       payload,approval_ref):
  jid=_id(job_id,"job id");tenant=_tenant(tenant_id);actor=_id(actor_id,"actor id")
  provider=_id(provider_id,"provider id");op=_id(operation,"operation");key=_id(idempotency_key,"idempotency key")
  encoded=_canonical(payload);digest=hashlib.sha256(encoded.encode()).hexdigest()
  cap=self.capability_lookup(tenant,provider)
  if not isinstance(cap,Capability) or op not in cap.operations:raise ProtocolError("operation not declared by provider capability")
  if len(encoded.encode())>cap.max_payload_bytes:raise ProtocolError("payload exceeds negotiated profile limit")
  if self.authorize(tenant,actor,cap.required_scope) is not True:raise ProtocolError("invocation scope denied")
  if not isinstance(approval_ref,str) or not approval_ref or len(approval_ref)>256 or self.approval_check(tenant,actor,provider,op,approval_ref,digest) is not True:
   raise ProtocolError("human approval bound to exact invocation input is required")
  old=self.job_get(tenant,actor,key)
  if old is not None:
   if old.input_sha256!=digest or old.provider_id!=provider or old.operation!=op:raise ProtocolError("idempotency key conflict")
   return old,False
  job=MobilityJob(jid,tenant,actor,provider,op,"accepted",key,digest,approval_ref)
  event={"event_id":"evt-"+hashlib.sha256((tenant+":"+actor+":"+jid+":"+key).encode()).hexdigest()[:32],"event_type":"job.accepted","job_id":jid,"tenant_id":tenant,"actor_id":actor,
         "provider_id":provider,"operation":op,"input_sha256":digest,"occurred_at":_timestamp()}
  if self.commit_job_bundle(job,event) is not True:raise ProtocolError("atomic job and event commit failed")
  return job,True
 def transition(self,*,tenant_id,actor_id,job_id,target,event_id,result=None,error_code=None,approval_ref=None):
  tenant=_tenant(tenant_id);actor=_id(actor_id,"actor id");jid=_id(job_id,"job id");eid=_id(event_id,"event id")
  job=self.job_get(tenant,actor,jid)
  if job is None:raise ProtocolError("job not found in tenant/actor scope")
  if target not in _TRANSITIONS.get(job.status,set()):raise ProtocolError("invalid job state transition")
  if target in {"cancel_requested","cancelled"}:
   if not isinstance(approval_ref,str) or not approval_ref or self.approval_check(tenant,actor,job.provider_id,"job.cancel",approval_ref,job.input_sha256) is not True:
    raise ProtocolError("human approval required for cancellation")
  if result is not None:
   if not isinstance(result,Mapping):raise ProtocolError("result must be an object")
   _canonical(result)
  if error_code is not None and (not isinstance(error_code,str) or not _ID.fullmatch(error_code)):raise ProtocolError("invalid error code")
  updated=MobilityJob(job.job_id,job.tenant_id,job.actor_id,job.provider_id,job.operation,target,
    job.idempotency_key,job.input_sha256,job.approval_ref,dict(result) if result is not None else None,error_code)
  event={"event_type":"job."+target,"job_id":jid,"event_id":eid,"tenant_id":tenant,"actor_id":actor,"occurred_at":_timestamp()}
  if self.commit_transition_bundle(job,updated,event) is not True:raise ProtocolError("atomic job transition and event commit failed")
  return updated
