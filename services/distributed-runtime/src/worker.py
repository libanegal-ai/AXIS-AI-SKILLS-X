"""At-least-once worker processor with fail-closed audit and bounded retries."""
from __future__ import annotations
from typing import Any,Callable,Mapping
from contracts import DurableQueue,IdempotencyStore,DurableAudit,ExecutionEnvelope,EnvelopeSigner
from envelope import validate_envelope

class WorkerProcessor:
 def __init__(self,queue:DurableQueue,idempotency:IdempotencyStore,audit:DurableAudit,
              signer:EnvelopeSigner,execute:Callable[[ExecutionEnvelope],Mapping[str,Any]],
              *,max_attempts:int=5,retry_delay_seconds:int=30,max_ttl_seconds:int=900):
  if max_attempts<1 or retry_delay_seconds<1: raise ValueError("retry policy must be positive")
  self.queue,self.idempotency,self.audit,self.signer,self.execute=queue,idempotency,audit,signer,execute
  self.max_attempts,self.retry_delay_seconds,self.max_ttl_seconds=max_attempts,retry_delay_seconds,max_ttl_seconds
 def process(self,envelope:ExecutionEnvelope,*,now:int)->str:
  try: validate_envelope(envelope,self.signer,now=now,max_ttl_seconds=self.max_ttl_seconds)
  except Exception:
   self.queue.dead_letter(envelope.message_id,reason_code="invalid_or_untrusted_envelope")
   return "dead_lettered"
  state=self.idempotency.begin(envelope.tenant_id,envelope.idempotency_key,envelope.message_id)
  if state=="completed":
   self.queue.acknowledge(envelope.message_id); return "duplicate_acknowledged"
  if state=="in_progress":
   self.queue.retry(envelope.message_id,delay_seconds=self.retry_delay_seconds,reason_code="idempotency_in_progress")
   return "deferred"
  if state!="started":
   self.queue.dead_letter(envelope.message_id,reason_code="idempotency_store_rejected")
   return "dead_lettered"
  try:
   result=self.execute(envelope)
   if not isinstance(result,Mapping): raise TypeError("worker handler must return mapping")
   self.audit.append(tenant_id=envelope.tenant_id,actor_id=envelope.actor_id,
    request_id=envelope.request_id,correlation_id=envelope.correlation_id,
    event_type="execution.completed",payload={"message_id":envelope.message_id,"skill_id":envelope.skill_id})
   self.idempotency.complete(envelope.tenant_id,envelope.idempotency_key,envelope.message_id,dict(result))
   self.queue.acknowledge(envelope.message_id)
   return "completed"
  except Exception as exc:
   code=type(exc).__name__[:64]
   try:
    self.audit.append(tenant_id=envelope.tenant_id,actor_id=envelope.actor_id,
     request_id=envelope.request_id,correlation_id=envelope.correlation_id,
     event_type="execution.failed",payload={"message_id":envelope.message_id,"error_code":code})
   except Exception:
    self.queue.retry(envelope.message_id,delay_seconds=self.retry_delay_seconds,reason_code="audit_unavailable")
    return "deferred_audit_unavailable"
   self.idempotency.fail(envelope.tenant_id,envelope.idempotency_key,envelope.message_id,code)
   if envelope.attempt>=self.max_attempts:
    self.queue.dead_letter(envelope.message_id,reason_code="max_attempts_exceeded")
    return "dead_lettered"
   self.queue.retry(envelope.message_id,delay_seconds=self.retry_delay_seconds,reason_code="execution_failed")
   return "retry_scheduled"
