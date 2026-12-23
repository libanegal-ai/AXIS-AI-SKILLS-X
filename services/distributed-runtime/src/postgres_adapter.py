"""PostgreSQL-backed durable queue, idempotency and audit adapters.

Uses a DB-API 2.0 connection factory. Each adapter instance is bound to one
trusted tenant, actor and worker identity; create separate instances per tenant.
"""
from __future__ import annotations
import hashlib,hmac,json,uuid
from contextlib import contextmanager
from dataclasses import asdict
from datetime import datetime,timezone
from typing import Any,Callable,Mapping
from contracts import ExecutionEnvelope,EnvelopeSigner
from envelope import canonical_bytes

class DuplicateIdempotencyKey(RuntimeError): pass
class LeaseLost(RuntimeError): pass
class PostgresTenantAdapter:
 def __init__(self,connection_factory:Callable[[],Any],*,tenant_id:str,actor_id:str,
              context_secret:bytes,context_key_id:str="axis-ci"):
  self.connection_factory=connection_factory
  self.tenant_id=str(uuid.UUID(tenant_id)); self.actor_id=str(uuid.UUID(actor_id))
  if not isinstance(context_secret,bytes) or len(context_secret)<32: raise ValueError("context signing secret must be at least 32 bytes")
  if not context_key_id or len(context_key_id)>64: raise ValueError("invalid context key id")
  self.context_secret=context_secret; self.context_key_id=context_key_id
 @contextmanager
 def transaction(self):
  conn=self.connection_factory()
  try:
   cur=conn.cursor()
   context_id=uuid.uuid4().hex
   material=f"{self.tenant_id}|{self.actor_id}|{context_id}|{self.context_key_id}".encode()
   signature=hmac.new(self.context_secret,material,hashlib.sha256).hexdigest()
   cur.execute("""SELECT set_config('axis.tenant_id',%s,true),
    set_config('axis.actor_id',%s,true),set_config('axis.context_id',%s,true),
    set_config('axis.context_key_id',%s,true),set_config('axis.context_signature',%s,true)""",
    (self.tenant_id,self.actor_id,context_id,self.context_key_id,signature))
   yield conn,cur
   conn.commit()
  except Exception:
   conn.rollback(); raise
  finally:
   conn.close()

class PostgresQueueAdapter(PostgresTenantAdapter):
 def __init__(self,connection_factory,*,tenant_id,actor_id,worker_id,signer:EnvelopeSigner,context_secret:bytes,context_key_id:str="axis-ci"):
  super().__init__(connection_factory,tenant_id=tenant_id,actor_id=actor_id,context_secret=context_secret,context_key_id=context_key_id)
  if not worker_id or len(worker_id)>128: raise ValueError("invalid worker id")
  self.worker_id=worker_id; self.signer=signer
 def publish_with_outbox(self,envelope:ExecutionEnvelope,audit_event:Mapping[str,Any])->None:
  if envelope.tenant_id!=self.tenant_id or envelope.actor_id!=self.actor_id: raise PermissionError("envelope tenant/actor mismatch")
  encoded=canonical_bytes(envelope); payload_hash=hashlib.sha256(encoded).hexdigest()
  body=json.dumps(asdict(envelope),sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
  with self.transaction() as (_,cur):
   cur.execute("""INSERT INTO axis_execution_jobs
    (tenant_id,actor_id,request_id,correlation_id,skill_id,skill_version,environment,
     idempotency_key,payload,payload_sha256,message_id,issued_at,expires_at,signature,envelope_json)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,%s::jsonb)
    ON CONFLICT (tenant_id,idempotency_key) DO NOTHING RETURNING id""",
    (self.tenant_id,self.actor_id,envelope.request_id,envelope.correlation_id,envelope.skill_id,
     envelope.skill_version,envelope.environment,envelope.idempotency_key,
     json.dumps(dict(envelope.payload),allow_nan=False),payload_hash,envelope.message_id,
     envelope.issued_at,envelope.expires_at,envelope.signature,body))
   row=cur.fetchone()
   if row is None: raise DuplicateIdempotencyKey("tenant idempotency key already exists")
   job_id=row[0]
   event=dict(audit_event)
   cur.execute("""INSERT INTO axis_execution_outbox(tenant_id,job_id,event_type,event_payload)
    VALUES (%s,%s,%s,%s::jsonb)""",
    (self.tenant_id,job_id,str(event.get("event_type","execution.requested")),
     json.dumps(event,sort_keys=True,allow_nan=False)))
 def lease_message(self,message_id:str,*,visibility_timeout_seconds:int=120)->str:
  if not 1<=visibility_timeout_seconds<=3600: raise ValueError("invalid visibility timeout")
  with self.transaction() as (_,cur):
   cur.execute("""UPDATE axis_execution_jobs SET status='leased',lease_owner=%s,
    lease_expires_at=now()+(%s * interval '1 second'),updated_at=now()
    WHERE tenant_id=%s AND message_id=%s AND
      ((status IN ('queued','retry_wait') AND available_at<=now())
       OR (status='leased' AND lease_expires_at<=now())) RETURNING id,attempt""",
    (self.worker_id,visibility_timeout_seconds,self.tenant_id,message_id))
   row=cur.fetchone()
   if row:
    cur.execute("""INSERT INTO axis_execution_attempts(tenant_id,job_id,attempt,worker_id,outcome,started_at)
     VALUES (%s,%s,%s,%s,'started',now()) ON CONFLICT (tenant_id,job_id,attempt,outcome) DO NOTHING""",(self.tenant_id,row[0],row[1],self.worker_id))
    return "leased"
   cur.execute("SELECT status FROM axis_execution_jobs WHERE tenant_id=%s AND message_id=%s",(self.tenant_id,message_id))
   existing=cur.fetchone()
   if existing is None: return "missing"
   return "completed" if existing[0]=="completed" else "defer"
 def receive(self,*,visibility_timeout_seconds:int)->ExecutionEnvelope|None:
  if isinstance(visibility_timeout_seconds,bool) or not isinstance(visibility_timeout_seconds,int) or not 1<=visibility_timeout_seconds<=3600:
   raise ValueError("invalid visibility timeout")
  with self.transaction() as (_,cur):
   cur.execute("""SELECT id,envelope_json FROM axis_execution_jobs
    WHERE tenant_id=%s AND ((status IN ('queued','retry_wait') AND available_at<=now())
      OR (status='leased' AND lease_expires_at<=now()))
    ORDER BY available_at,created_at LIMIT 1 FOR UPDATE SKIP LOCKED""",(self.tenant_id,))
   row=cur.fetchone()
   if row is None: return None
   job_id,raw=row
   cur.execute("""UPDATE axis_execution_jobs SET status='leased',lease_owner=%s,
    lease_expires_at=now()+(%s * interval '1 second'),updated_at=now()
    WHERE tenant_id=%s AND id=%s""",(self.worker_id,visibility_timeout_seconds,self.tenant_id,job_id))
   cur.execute("""INSERT INTO axis_execution_attempts(tenant_id,job_id,attempt,worker_id,outcome,started_at)
    SELECT tenant_id,id,attempt,%s,'started',now() FROM axis_execution_jobs
    WHERE tenant_id=%s AND id=%s ON CONFLICT (tenant_id,job_id,attempt,outcome) DO NOTHING""",(self.worker_id,self.tenant_id,job_id))
   data=raw if isinstance(raw,dict) else json.loads(raw)
   return ExecutionEnvelope(**data)
 def acknowledge(self,message_id:str)->None:
  with self.transaction() as (_,cur):
   cur.execute("""UPDATE axis_execution_jobs SET status='completed',completed_at=now(),
    lease_owner=NULL,lease_expires_at=NULL,updated_at=now()
    WHERE tenant_id=%s AND message_id=%s AND status='leased' AND lease_owner=%s""",
    (self.tenant_id,message_id,self.worker_id))
   if cur.rowcount!=1: raise LeaseLost("worker lease no longer owns this message")
   cur.execute("""INSERT INTO axis_execution_attempts(tenant_id,job_id,attempt,worker_id,outcome,finished_at)
    SELECT tenant_id,id,attempt,%s,'completed',now() FROM axis_execution_jobs
    WHERE tenant_id=%s AND message_id=%s""",(self.worker_id,self.tenant_id,message_id))
 def retry(self,message_id:str,*,delay_seconds:int,reason_code:str)->None:
  if isinstance(delay_seconds,bool) or not isinstance(delay_seconds,int) or not 1<=delay_seconds<=86400: raise ValueError("invalid retry delay")
  with self.transaction() as (_,cur):
   cur.execute("""SELECT id,envelope_json FROM axis_execution_jobs
    WHERE tenant_id=%s AND message_id=%s AND status='leased' AND lease_owner=%s FOR UPDATE""",
    (self.tenant_id,message_id,self.worker_id))
   row=cur.fetchone()
   if row is None: raise LeaseLost("worker lease no longer owns this message")
   job_id,raw=row; data=raw if isinstance(raw,dict) else json.loads(raw)
   data["attempt"]=int(data["attempt"])+1
   cur.execute("""INSERT INTO axis_execution_attempts(tenant_id,job_id,attempt,worker_id,outcome,error_code,finished_at)
    SELECT tenant_id,id,attempt,%s,'retry_scheduled',%s,now() FROM axis_execution_jobs
    WHERE tenant_id=%s AND id=%s""",(self.worker_id,reason_code[:64],self.tenant_id,job_id))
   data["message_id"]=str(uuid.uuid4()); data["signature"]=""
   unsigned=ExecutionEnvelope(**data); signature=self.signer.sign(canonical_bytes(unsigned))
   data["signature"]=signature
   cur.execute("""UPDATE axis_execution_jobs SET status='retry_wait',attempt=%s,message_id=%s,
    available_at=now()+(%s * interval '1 second'),lease_owner=NULL,lease_expires_at=NULL,
    envelope_json=%s::jsonb,signature=%s,updated_at=now()
    WHERE tenant_id=%s AND id=%s""",
    (data["attempt"],data["message_id"],delay_seconds,json.dumps(data,sort_keys=True,allow_nan=False),
     signature,self.tenant_id,job_id))
   cur.execute("""INSERT INTO axis_execution_outbox(tenant_id,job_id,event_type,event_payload,next_attempt_at)
    VALUES (%s,%s,%s,%s::jsonb,now()+(%s * interval '1 second'))""",
    (self.tenant_id,job_id,"execution.retry."+str(data["attempt"]),
     json.dumps({"message_id":data["message_id"],"reason_code":reason_code[:64]},sort_keys=True),delay_seconds))
 def dead_letter(self,message_id:str,*,reason_code:str)->None:
  with self.transaction() as (_,cur):
   cur.execute("""SELECT id,payload_sha256 FROM axis_execution_jobs
    WHERE tenant_id=%s AND message_id=%s AND status IN ('queued','retry_wait','leased')
    AND (status<>'leased' OR lease_owner=%s) FOR UPDATE""",
    (self.tenant_id,message_id,self.worker_id))
   row=cur.fetchone()
   if row is None: raise LeaseLost("message not found or lease lost")
   job_id,payload_hash=row
   cur.execute("""INSERT INTO axis_execution_attempts(tenant_id,job_id,attempt,worker_id,outcome,error_code,finished_at)
    SELECT tenant_id,id,attempt,%s,'dead_lettered',%s,now() FROM axis_execution_jobs
    WHERE tenant_id=%s AND id=%s""",(self.worker_id,reason_code[:64],self.tenant_id,job_id))
   cur.execute("""INSERT INTO axis_execution_dead_letters(tenant_id,job_id,reason_code,payload_sha256)
    VALUES (%s,%s,%s,%s)""",(self.tenant_id,job_id,reason_code,payload_hash))
   cur.execute("""UPDATE axis_execution_jobs SET status='dead_lettered',lease_owner=NULL,
    lease_expires_at=NULL,updated_at=now() WHERE tenant_id=%s AND id=%s""",(self.tenant_id,job_id))

class PostgresIdempotencyStore(PostgresTenantAdapter):
 def begin(self,tenant_id:str,key:str,message_id:str)->str:
  if str(uuid.UUID(tenant_id))!=self.tenant_id: raise PermissionError("tenant mismatch")
  with self.transaction() as (_,cur):
   cur.execute("""INSERT INTO axis_execution_inbox
    (tenant_id,message_id,idempotency_key,worker_id,state,lease_expires_at)
    VALUES (%s,%s,%s,%s,'in_progress',now()+interval '15 minutes')
    ON CONFLICT (tenant_id,idempotency_key) DO UPDATE SET
     message_id=EXCLUDED.message_id,worker_id=EXCLUDED.worker_id,state='in_progress',
     lease_expires_at=EXCLUDED.lease_expires_at,updated_at=now()
    WHERE axis_execution_inbox.state='failed'
       OR (axis_execution_inbox.state='in_progress' AND axis_execution_inbox.lease_expires_at<now())
    RETURNING state""",(self.tenant_id,message_id,key,self.actor_id))
   row=cur.fetchone()
   if row: return "started"
   cur.execute("SELECT state FROM axis_execution_inbox WHERE tenant_id=%s AND idempotency_key=%s",(self.tenant_id,key))
   existing=cur.fetchone()
   if not existing: raise RuntimeError("idempotency state disappeared")
   return "completed" if existing[0]=="completed" else "in_progress"
 def complete(self,tenant_id:str,key:str,message_id:str,result:Mapping[str,Any])->None:
  if str(uuid.UUID(tenant_id))!=self.tenant_id: raise PermissionError("tenant mismatch")
  with self.transaction() as (_,cur):
   cur.execute("""UPDATE axis_execution_inbox SET state='completed',result=%s::jsonb,
    lease_expires_at=NULL,updated_at=now()
    WHERE tenant_id=%s AND idempotency_key=%s AND message_id=%s AND state='in_progress'""",
    (json.dumps(dict(result),allow_nan=False),self.tenant_id,key,message_id))
   if cur.rowcount!=1: raise RuntimeError("idempotency completion transition rejected")
 def fail(self,tenant_id:str,key:str,message_id:str,reason_code:str)->None:
  if str(uuid.UUID(tenant_id))!=self.tenant_id: raise PermissionError("tenant mismatch")
  with self.transaction() as (_,cur):
   cur.execute("""UPDATE axis_execution_inbox SET state='failed',error_code=%s,
    lease_expires_at=NULL,updated_at=now()
    WHERE tenant_id=%s AND idempotency_key=%s AND message_id=%s AND state='in_progress'""",
    (reason_code,self.tenant_id,key,message_id))
   if cur.rowcount!=1: raise RuntimeError("idempotency failure transition rejected")


class PostgresOutboxStore(PostgresTenantAdapter):
 def __init__(self,connection_factory,*,tenant_id,actor_id,relay_id,context_secret:bytes,context_key_id:str="axis-ci"):
  super().__init__(connection_factory,tenant_id=tenant_id,actor_id=actor_id,context_secret=context_secret,context_key_id=context_key_id)
  if not relay_id or len(relay_id)>128: raise ValueError("invalid relay id")
  self.relay_id=relay_id
 def claim_next(self,*,lease_seconds:int=30):
  if isinstance(lease_seconds,bool) or not isinstance(lease_seconds,int) or not 1<=lease_seconds<=600:
   raise ValueError("invalid outbox lease")
  with self.transaction() as (_,cur):
   cur.execute("""SELECT o.id,j.envelope_json,o.event_type FROM axis_execution_outbox o
    JOIN axis_execution_jobs j ON j.id=o.job_id AND j.tenant_id=o.tenant_id
    WHERE o.tenant_id=%s AND o.published_at IS NULL AND o.next_attempt_at<=now()
      AND (o.lease_expires_at IS NULL OR o.lease_expires_at<=now())
    ORDER BY o.created_at LIMIT 1 FOR UPDATE OF o SKIP LOCKED""",(self.tenant_id,))
   row=cur.fetchone()
   if row is None: return None
   event_id,raw,event_type=row
   cur.execute("""UPDATE axis_execution_outbox SET lease_owner=%s,
    lease_expires_at=now()+(%s * interval '1 second'),publish_attempts=publish_attempts+1
    WHERE tenant_id=%s AND id=%s""",(self.relay_id,lease_seconds,self.tenant_id,event_id))
   data=raw if isinstance(raw,dict) else json.loads(raw)
   return {"event_id":str(event_id),"event_type":event_type,"envelope":data}
 def mark_published(self,event_id:str)->None:
  with self.transaction() as (_,cur):
   cur.execute("""UPDATE axis_execution_outbox SET published_at=now(),lease_owner=NULL,
    lease_expires_at=NULL,last_error_code=NULL
    WHERE tenant_id=%s AND id=%s AND lease_owner=%s AND published_at IS NULL""",
    (self.tenant_id,event_id,self.relay_id))
   if cur.rowcount!=1: raise LeaseLost("outbox lease lost before publish confirmation")
 def release(self,event_id:str,*,delay_seconds:int,error_code:str)->None:
  if isinstance(delay_seconds,bool) or not isinstance(delay_seconds,int) or not 1<=delay_seconds<=3600:
   raise ValueError("invalid outbox retry delay")
  with self.transaction() as (_,cur):
   cur.execute("""UPDATE axis_execution_outbox SET lease_owner=NULL,lease_expires_at=NULL,
    next_attempt_at=now()+(%s * interval '1 second'),last_error_code=%s
    WHERE tenant_id=%s AND id=%s AND lease_owner=%s AND published_at IS NULL""",
    (delay_seconds,error_code[:64],self.tenant_id,event_id,self.relay_id))
   if cur.rowcount!=1: raise LeaseLost("outbox lease lost before release")

class PostgresDurableAudit(PostgresTenantAdapter):
 def append(self,*,tenant_id:str,actor_id:str,request_id:str,correlation_id:str,
            event_type:str,payload:Mapping[str,Any])->None:
  if str(uuid.UUID(tenant_id))!=self.tenant_id or str(uuid.UUID(actor_id))!=self.actor_id:
   raise PermissionError("audit tenant/actor mismatch")
  event_key=hashlib.sha256((request_id+"|"+correlation_id+"|"+event_type+"|"+
   json.dumps(dict(payload),sort_keys=True,separators=(",",":"),allow_nan=False)).encode()).hexdigest()
  with self.transaction() as (_,cur):
   cur.execute("""INSERT INTO axis_tenant_audit_events
    (tenant_id,actor_id,request_id,correlation_id,event_type,event_key,event_payload)
    VALUES (%s,%s,%s,%s,%s,%s,%s::jsonb) ON CONFLICT (tenant_id,event_key) DO NOTHING""",
    (self.tenant_id,self.actor_id,request_id,correlation_id,event_type,event_key,
     json.dumps(dict(payload),sort_keys=True,allow_nan=False)))
