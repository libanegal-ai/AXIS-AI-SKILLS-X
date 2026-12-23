import os,uuid,unittest
try:
 import pg8000.dbapi
except ImportError:
 pg8000=None
from contracts import ExecutionEnvelope
from envelope import HMACEnvelopeSigner,canonical_bytes
from postgres_adapter import (PostgresQueueAdapter,PostgresIdempotencyStore,
 PostgresDurableAudit,DuplicateIdempotencyKey)
from worker import WorkerProcessor

@unittest.skipUnless(pg8000 and os.getenv("AXIS_PG_HOST"),"PostgreSQL integration service not configured")
class PostgresAdapterIntegrationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.signer=HMACEnvelopeSigner(b"Z"*32)
  def runtime_connect():
   return pg8000.dbapi.connect(user=os.environ["AXIS_PG_USER"],
    password=os.environ["AXIS_PG_PASSWORD"],host=os.environ["AXIS_PG_HOST"],
    port=int(os.getenv("AXIS_PG_PORT","5432")),database=os.environ["AXIS_PG_DATABASE"])
  def admin_connect():
   return pg8000.dbapi.connect(user=os.environ["AXIS_PG_ADMIN_USER"],
    password=os.environ["AXIS_PG_ADMIN_PASSWORD"],host=os.environ["AXIS_PG_HOST"],
    port=int(os.getenv("AXIS_PG_PORT","5432")),database=os.environ["AXIS_PG_DATABASE"])
  cls.runtime_connect=staticmethod(runtime_connect)
  cls.admin_connect=staticmethod(admin_connect)
 @classmethod
 def create_identity(cls):
  tenant=str(uuid.uuid4()); actor=str(uuid.uuid4()); suffix=uuid.uuid4().hex
  conn=cls.admin_connect()
  try:
   cur=conn.cursor()
   cur.execute("INSERT INTO axis_accounts(id,email,display_name,password_hash) VALUES (%s,%s,%s,%s)",
    (actor,"test-"+suffix+"@example.invalid","Synthetic Integration Actor","test-only-not-a-password-hash"))
   cur.execute("INSERT INTO axis_tenants(id,tenant_key,name) VALUES (%s,%s,%s)",
    (tenant,"t-"+suffix[:24],"Synthetic Integration Tenant"))
   conn.commit()
  except Exception:
   conn.rollback(); raise
  finally: conn.close()
  return tenant,actor
 def setUp(self):
  self.tenant_a,self.actor_a=self.create_identity()
  self.context_secret=os.environ['AXIS_PG_CONTEXT_SECRET'].encode()
  self.queue_a=PostgresQueueAdapter(self.runtime_connect,tenant_id=self.tenant_a,
   actor_id=self.actor_a,context_secret=self.context_secret,worker_id="worker-"+uuid.uuid4().hex[:10],signer=self.signer)
  self.ids_a=PostgresIdempotencyStore(self.runtime_connect,tenant_id=self.tenant_a,actor_id=self.actor_a,context_secret=self.context_secret)
  self.audit_a=PostgresDurableAudit(self.runtime_connect,tenant_id=self.tenant_a,actor_id=self.actor_a,context_secret=self.context_secret)
 def envelope(self,tenant=None,actor=None,key=None):
  tenant=tenant or self.tenant_a; actor=actor or self.actor_a
  key=key or "idem-"+uuid.uuid4().hex; now=2000000000
  unsigned=ExecutionEnvelope("msg-"+uuid.uuid4().hex,tenant,actor,"req-"+uuid.uuid4().hex,
   "corr-"+uuid.uuid4().hex,"axis.foundational.mobility-data-interpretation","0.1.0",
   "test",now,now+300,1,key,{"sample":{"speed":12}},"")
  return ExecutionEnvelope(**{**unsigned.__dict__,"signature":self.signer.sign(canonical_bytes(unsigned))})
 def test_atomic_job_and_outbox_and_worker_completion(self):
  env=self.envelope()
  self.queue_a.publish_with_outbox(env,{"event_type":"execution.requested","message_id":env.message_id})
  self.assertEqual(self.queue_a.lease_message(env.message_id),"leased")
  worker=WorkerProcessor(self.queue_a,self.ids_a,self.audit_a,self.signer,
   lambda e:{"assessment":"synthetic-pass"},max_attempts=3,retry_delay_seconds=2)
  self.assertEqual(worker.process(env,now=2000000001),"completed")
  with self.queue_a.transaction() as (_,cur):
   cur.execute("SELECT status FROM axis_execution_jobs WHERE tenant_id=%s AND message_id=%s",(self.tenant_a,env.message_id))
   self.assertEqual(cur.fetchone()[0],"completed")
   cur.execute("SELECT count(*) FROM axis_execution_outbox WHERE tenant_id=%s AND event_payload->>'message_id'=%s",(self.tenant_a,env.message_id))
   self.assertEqual(cur.fetchone()[0],1)
   cur.execute("SELECT count(*) FROM axis_tenant_audit_events WHERE tenant_id=%s AND event_payload->>'message_id'=%s",(self.tenant_a,env.message_id))
   self.assertGreaterEqual(cur.fetchone()[0],1)
 def test_duplicate_tenant_idempotency_rolls_back_new_job(self):
  env=self.envelope(key="same-"+uuid.uuid4().hex)
  self.queue_a.publish_with_outbox(env,{"event_type":"execution.requested","message_id":env.message_id})
  duplicate=self.envelope(key=env.idempotency_key)
  with self.assertRaises(DuplicateIdempotencyKey):
   self.queue_a.publish_with_outbox(duplicate,{"event_type":"execution.requested","message_id":duplicate.message_id})
  with self.queue_a.transaction() as (_,cur):
   cur.execute("SELECT count(*) FROM axis_execution_jobs WHERE tenant_id=%s AND idempotency_key=%s",(self.tenant_a,env.idempotency_key))
   self.assertEqual(cur.fetchone()[0],1)
   cur.execute("SELECT count(*) FROM axis_execution_outbox o JOIN axis_execution_jobs j ON j.id=o.job_id WHERE o.tenant_id=%s AND j.idempotency_key=%s",(self.tenant_a,env.idempotency_key))
   self.assertEqual(cur.fetchone()[0],1)
 def test_tenant_rls_hides_other_tenant_rows(self):
  tenant_b,actor_b=self.create_identity()
  env_b=self.envelope(tenant_b,actor_b)
  queue_b=PostgresQueueAdapter(self.runtime_connect,tenant_id=tenant_b,actor_id=actor_b,
   worker_id="worker-b",signer=self.signer,context_secret=self.context_secret)
  queue_b.publish_with_outbox(env_b,{"event_type":"execution.requested","message_id":env_b.message_id})
  audit_b=PostgresDurableAudit(self.runtime_connect,tenant_id=tenant_b,actor_id=actor_b,context_secret=self.context_secret)
  audit_b.append(tenant_id=tenant_b,actor_id=actor_b,request_id="tenant-b-audit",
   correlation_id="tenant-b-corr",event_type="tenant.test",payload={"safe":True})
  with self.queue_a.transaction() as (_,cur):
   cur.execute("SELECT count(*) FROM axis_execution_jobs WHERE tenant_id=%s",(tenant_b,))
   self.assertEqual(cur.fetchone()[0],0)
   cur.execute("SELECT count(*) FROM axis_tenant_audit_heads WHERE tenant_id=%s",(tenant_b,))
   self.assertEqual(cur.fetchone()[0],0)
 def test_audit_chain_sequence_and_replay_idempotency(self):
  request="audit-"+uuid.uuid4().hex; correlation="corr-"+uuid.uuid4().hex
  payload={"message_id":"audit-message-"+uuid.uuid4().hex}
  self.audit_a.append(tenant_id=self.tenant_a,actor_id=self.actor_a,request_id=request,
   correlation_id=correlation,event_type="execution.completed",payload=payload)
  self.audit_a.append(tenant_id=self.tenant_a,actor_id=self.actor_a,request_id=request,
   correlation_id=correlation,event_type="execution.completed",payload=payload)
  with self.audit_a.transaction() as (_,cur):
   cur.execute("SELECT count(*),min(sequence),max(sequence) FROM axis_tenant_audit_events WHERE tenant_id=%s AND request_id=%s",(self.tenant_a,request))
   count,lo,hi=cur.fetchone()
   self.assertEqual(count,1); self.assertEqual(lo,hi)
   cur.execute("""SELECT h.last_sequence,h.last_hash,e.event_hash
    FROM axis_tenant_audit_heads h JOIN axis_tenant_audit_events e
      ON e.tenant_id=h.tenant_id AND e.sequence=h.last_sequence
    WHERE h.tenant_id=%s""",(self.tenant_a,))
   head_sequence,head_hash,event_hash=cur.fetchone()
   self.assertEqual(head_sequence,hi); self.assertEqual(head_hash,event_hash)
 def test_retry_re_signs_envelope_and_increments_attempt(self):
  env=self.envelope()
  self.queue_a.publish_with_outbox(env,{"event_type":"execution.requested","message_id":env.message_id})
  self.assertEqual(self.queue_a.lease_message(env.message_id),"leased")
  self.queue_a.retry(env.message_id,delay_seconds=1,reason_code="integration_retry")
  with self.queue_a.transaction() as (_,cur):
   cur.execute("SELECT message_id,attempt,status FROM axis_execution_jobs WHERE tenant_id=%s AND idempotency_key=%s",(self.tenant_a,env.idempotency_key))
   new_message_id,attempt,status=cur.fetchone()
   self.assertNotEqual(new_message_id,env.message_id); self.assertEqual(attempt,2); self.assertEqual(status,"retry_wait")
   cur.execute("SELECT count(*) FROM axis_execution_outbox WHERE tenant_id=%s AND event_type=%s",(self.tenant_a,"execution.retry.2"))
   self.assertEqual(cur.fetchone()[0],1)
 def test_unsigned_session_gucs_cannot_select_tenant(self):
  conn=self.runtime_connect()
  try:
   cur=conn.cursor()
   cur.execute("""SELECT set_config('axis.tenant_id',%s,true),
    set_config('axis.actor_id',%s,true),set_config('axis.context_id','forged-context',true),
    set_config('axis.context_key_id','axis-ci',true),set_config('axis.context_signature',%s,true)""",
    (self.tenant_a,self.actor_a,"0"*64))
   cur.execute("SELECT axis_current_tenant_id(),axis_current_actor_id()")
   tenant,actor=cur.fetchone()
   self.assertIsNone(tenant); self.assertIsNone(actor)
   cur.execute("SELECT count(*) FROM axis_execution_jobs")
   self.assertEqual(cur.fetchone()[0],0)
  finally:
   conn.rollback(); conn.close()
  with self.queue_a.transaction() as (_,cur):
   cur.execute("SELECT axis_current_tenant_id(),axis_current_actor_id()")
   tenant,actor=cur.fetchone()
   self.assertEqual(str(tenant),self.tenant_a); self.assertEqual(str(actor),self.actor_a)
 def test_wrong_tenant_context_cannot_publish_envelope(self):
  tenant_b,actor_b=self.create_identity()
  env=self.envelope(tenant_b,actor_b)
  with self.assertRaises(PermissionError):
   self.queue_a.publish_with_outbox(env,{"event_type":"execution.requested"})
if __name__=="__main__": unittest.main()
