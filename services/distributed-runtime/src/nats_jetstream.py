"""NATS JetStream transactional-outbox relay and secure worker consumer."""
from __future__ import annotations
import asyncio,json,time
from dataclasses import asdict
from typing import Any,Callable,Mapping
from contracts import ExecutionEnvelope,EnvelopeSigner
from envelope import validate_envelope
from worker import WorkerProcessor

SUBJECT="axis.execution.v1"
STREAM="AXIS_EXECUTIONS"

class NatsJetStreamOutboxRelay:
 def __init__(self,nc,store,*,subject:str=SUBJECT,stream:str=STREAM):
  self.nc,self.store,self.subject,self.stream=nc,store,subject,stream
 async def ensure_stream(self):
  js=self.nc.jetstream()
  try: await js.stream_info(self.stream)
  except Exception:
   from nats.js.api import StreamConfig,StorageType,RetentionPolicy
   await js.add_stream(config=StreamConfig(name=self.stream,subjects=[self.subject],
    storage=StorageType.FILE,retention=RetentionPolicy.WORK_QUEUE))
 async def relay_once(self)->bool:
  record=self.store.claim_next()
  if record is None: return False
  try:
   envelope=record["envelope"]
   message_id=envelope["message_id"]
   body=json.dumps(envelope,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
   await self.nc.jetstream().publish(self.subject,body,headers={"Nats-Msg-Id":message_id})
   self.store.mark_published(record["event_id"])
   return True
  except Exception as exc:
   try: self.store.release(record["event_id"],delay_seconds=5,error_code=type(exc).__name__)
   except Exception: pass
   raise

class NatsJetStreamWorker:
 """One-message pull consumer. Factories create DB adapters only after signature validation."""
 def __init__(self,nc,*,signer:EnvelopeSigner,worker_id:str,
              queue_factory:Callable[[ExecutionEnvelope],Any],
              idempotency_factory:Callable[[ExecutionEnvelope],Any],
              audit_factory:Callable[[ExecutionEnvelope],Any],
              execute:Callable[[ExecutionEnvelope],Mapping[str,Any]],
              durable:str="axis-foundational-workers",subject:str=SUBJECT,stream:str=STREAM):
  self.nc,self.signer,self.worker_id=nc,signer,worker_id
  self.queue_factory,self.idempotency_factory,self.audit_factory=queue_factory,idempotency_factory,audit_factory
  self.execute,self.durable,self.subject,self.stream=execute,durable,subject,stream
  self.subscription=None
 async def ensure_consumer(self):
  js=self.nc.jetstream()
  try: await js.stream_info(self.stream)
  except Exception:
   from nats.js.api import StreamConfig,StorageType,RetentionPolicy
   await js.add_stream(config=StreamConfig(name=self.stream,subjects=[self.subject],
    storage=StorageType.FILE,retention=RetentionPolicy.WORK_QUEUE))
  self.subscription=await js.pull_subscribe(self.subject,durable=self.durable,stream=self.stream)
 async def run_once(self,*,fetch_timeout:float=2.0)->str:
  if self.subscription is None: await self.ensure_consumer()
  try: messages=await self.subscription.fetch(1,timeout=fetch_timeout)
  except Exception as exc:
   if type(exc).__name__ in {"TimeoutError","FetchTimeoutError"}: return "empty"
   raise
  msg=messages[0]
  try:
   raw=json.loads(msg.data.decode("utf-8"))
   envelope=ExecutionEnvelope(**raw)
   validate_envelope(envelope,self.signer,now=int(time.time()))
  except Exception:
   await msg.term()
   return "invalid_terminated"
  queue=self.queue_factory(envelope)
  lease=queue.lease_message(envelope.message_id)
  if lease=="completed":
   await msg.ack(); return "duplicate_acknowledged"
  if lease!="leased":
   if lease=="missing": await msg.term(); return "orphan_terminated"
   await msg.nak(delay=2); return "deferred"
  processor=WorkerProcessor(queue,self.idempotency_factory(envelope),
   self.audit_factory(envelope),self.signer,self.execute)
  result=processor.process(envelope,now=int(time.time()))
  if result in {"completed","duplicate_acknowledged","retry_scheduled",
                "dead_lettered","deferred_audit_unavailable","deferred"}:
   await msg.ack()
  else:
   await msg.nak(delay=2)
  return result
