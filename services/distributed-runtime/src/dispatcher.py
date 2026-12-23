"""Trusted dispatcher: validate policy before durable enqueue via injected host."""
from __future__ import annotations
import time,uuid
from typing import Any,Callable,Mapping
from contracts import DurableQueue,ExecutionEnvelope,EnvelopeSigner
from envelope import canonical_bytes

class DispatchDenied(PermissionError): pass

class ExecutionDispatcher:
 def __init__(self,queue:DurableQueue,signer:EnvelopeSigner,
              authorize:Callable[[Mapping[str,Any]],bool],*,clock:Callable[[],int]=lambda:int(time.time())):
  self.queue,self.signer,self.authorize,self.clock=queue,signer,authorize,clock
 def submit(self,*,tenant_id:str,actor_id:str,request_id:str,correlation_id:str,
            skill_id:str,skill_version:str,environment:str,idempotency_key:str,
            payload:Mapping[str,Any],ttl_seconds:int=300)->ExecutionEnvelope:
  request={"tenant_id":tenant_id,"actor_id":actor_id,"request_id":request_id,
   "correlation_id":correlation_id,"skill_id":skill_id,"skill_version":skill_version,
   "environment":environment,"payload":payload}
  if self.authorize(request) is not True: raise DispatchDenied("execution policy denied")
  if isinstance(ttl_seconds,bool) or not isinstance(ttl_seconds,int) or not 1<=ttl_seconds<=900: raise DispatchDenied("execution TTL outside policy")
  if not isinstance(payload,Mapping): raise DispatchDenied("execution payload must be an object")
  now=self.clock()
  unsigned=ExecutionEnvelope(str(uuid.uuid4()),tenant_id,actor_id,request_id,correlation_id,
   skill_id,skill_version,environment,now,now+ttl_seconds,1,idempotency_key,dict(payload),"")
  signature=self.signer.sign(canonical_bytes(unsigned))
  envelope=ExecutionEnvelope(**{**unsigned.__dict__,"signature":signature})
  # Host adapter must commit the job and outbox event in one database transaction.
  self.queue.publish_with_outbox(envelope,{"event_type":"execution.requested",
   "tenant_id":tenant_id,"actor_id":actor_id,"request_id":request_id,
   "correlation_id":correlation_id,"message_id":envelope.message_id,
   "skill_id":skill_id,"skill_version":skill_version})
  return envelope
