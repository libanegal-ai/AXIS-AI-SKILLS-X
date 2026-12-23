"""Trusted dispatcher: validate policy before durable enqueue via injected host."""
from __future__ import annotations
import time,uuid
from typing import Any,Callable,Mapping
from contracts import DurableQueue,ExecutionEnvelope,EnvelopeSigner,DurableAudit
from envelope import canonical_bytes

class DispatchDenied(PermissionError): pass

class ExecutionDispatcher:
 def __init__(self,queue:DurableQueue,signer:EnvelopeSigner,audit:DurableAudit,
              authorize:Callable[[Mapping[str,Any]],bool],*,clock:Callable[[],int]=lambda:int(time.time())):
  self.queue,self.signer,self.audit,self.authorize,self.clock=queue,signer,audit,authorize,clock
 def submit(self,*,tenant_id:str,actor_id:str,request_id:str,correlation_id:str,
            skill_id:str,skill_version:str,environment:str,idempotency_key:str,
            payload:Mapping[str,Any],ttl_seconds:int=300)->ExecutionEnvelope:
  request={"tenant_id":tenant_id,"actor_id":actor_id,"request_id":request_id,
   "correlation_id":correlation_id,"skill_id":skill_id,"skill_version":skill_version,
   "environment":environment,"payload":payload}
  if self.authorize(request) is not True: raise DispatchDenied("execution policy denied")
  now=self.clock()
  unsigned=ExecutionEnvelope(str(uuid.uuid4()),tenant_id,actor_id,request_id,correlation_id,
   skill_id,skill_version,environment,now,now+ttl_seconds,1,idempotency_key,dict(payload),"")
  signature=self.signer.sign(canonical_bytes(unsigned))
  envelope=ExecutionEnvelope(**{**unsigned.__dict__,"signature":signature})
  # Durable audit is written before enqueue; host should use a transactional outbox
  # adapter so audit and publish intent commit atomically.
  self.audit.append(tenant_id=tenant_id,actor_id=actor_id,request_id=request_id,
   correlation_id=correlation_id,event_type="execution.requested",
   payload={"message_id":envelope.message_id,"skill_id":skill_id,"skill_version":skill_version})
  self.queue.publish(envelope)
  return envelope
