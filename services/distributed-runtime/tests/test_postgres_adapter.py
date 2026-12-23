import json,os,uuid,unittest
from pathlib import Path
try:
 import pg8000.dbapi
except ImportError:
 pg8000=None
from contracts import ExecutionEnvelope
from envelope import HMACEnvelopeSigner
from postgres_adapter import (PostgresQueueAdapter,PostgresIdempotencyStore,
 PostgresDurableAudit,DuplicateIdempotencyKey)
from worker import WorkerProcessor

TENANT_A="10000000-0000-4000-8000-000000000001"
ACTOR_A="20000000-0000-4000-8000-000000000001"
TENANT_B="10000000-0000-4000-8000-000000000002"
ACTOR_B="20000000-0000-4000-8000-000000000002"

@unittest.skipUnless(pg8000 and os.getenv("AXIS_PG_HOST"),"PostgreSQL integration service not configured")
class PostgresAdapterIntegrationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.signer=HMACEnvelopeSigner(b"Z"*32)
  def connect():
   return pg8000.dbapi.connect(user=os.environ["AXIS_PG_USER"],
    password=os.environ["AXIS_PG_PASSWORD"],host=os.environ["AXIS_PG_HOST"],
    port=int(os.getenv("AXIS_PG_PORT","5432")),database=os.environ["AXIS_PG_DATABASE"])
  cls.connect=staticmethod(connect)
  cls.queue_a=PostgresQueueAdapter(connect,tenant_id=TENANT_A,actor_id=ACTOR_A,worker_id="worker-a",signer=cls.signer)
  cls.queue_b=PostgresQueueAdapter(connect,tenant_id=TENANT_B,actor_id=ACTOR_B,worker_id="worker-b",signer=cls.signer)
  cls.ids_a=PostgresIdempotencyStore(connect,tenant_id=TENANT_A,actor_id=ACTOR_A)
  cls.audit_a=PostgresDurableAudit(connect,tenant_id=TENANT_A,actor_id=ACTOR_A)
 def envelope(self,tenant=TENANT_A,actor=ACTOR_A,key=None):
  key=key or "idem-"+uuid.uuid4().hex
  now=2000000000
  unsigned=ExecutionEnvelope("msg-"+uuid.uuid4().hex,tenant,actor,"req-"+uuid.uuid4().hex,
   "corr-"+uuid.uuid4().hex,"axis.foundational.mobility-data-interpretation","0.1.0",
   "test",now,now+300,1,key,{"sample":{"speed":12}},"")
  from envelope import canonical_bytes
  return ExecutionEnvelope(**{**unsigned.__dict__,"signature":self.signer.sign(canonical_bytes(unsigned))})
 def test_atomic_job_and_outbox_and_worker_completion(self):
  env=self.envelope()
  self.queue_a.publish_with_outbox(env,{"event_type":"execution.requested","message_id":env.message_id})
  received=self.queue_a.receive(visibility_timeout_seconds=60)
  self.assertEqual(received.message_id,env.message_id)
  worker=WorkerProcessor(self.queue_a,self.ids_a,self.audit_a,self.signer,
   lambda e:{"assessment":"synthetic-pass"},max_attempts=3,retry_delay_seconds=2)
  self.assertEqual(worker.process(received,now=2000000001),"completed")
  conn=self.connect()
  try:
   cur=conn.cursor()
   cur.execute("SELECT status FROM axis_execution_jobs WHERE tenant_id=%s AND message_id=%s",(TENANT_A,env.message_id))
   self.assertEqual(cur.fetchone()[0],"completed")
   cur.execute("SELECT count(*) FROM axis_execution_outbox WHERE tenant_id=%s AND event_payload->>'message_id'=%s",(TENANT_A,env.message_id))
   self.assertEqual(cur.fetchone()[0],1)
   cur.execute("SELECT count(*) FROM axis_tenant_audit_events WHERE tenant_id=%s AND event_payload->>'message_id'=%s",(TENANT_A,env.message_id))
   self.assertGreaterEqual(cur.fetchone()[0],1)
  finally: conn.close()
 def test_duplicate_tenant_idempotency_rolls_back_new_job(self):
  env=self.envelope(key="same-"+uuid.uuid4().hex)
  self.queue_a.publish_with_outbox(env,{"event_type":"execution.requested","message_id":env.message_id})
  duplicate=self.envelope(key=env.idempotency_key)
  with self.assertRaises(DuplicateIdempotencyKey):
   self.queue_a.publish_with_outbox(duplicate,{"event_type":"execution.requested","message_id":duplicate.message_id})
  conn=self.connect()
  try:
   cur=conn.cursor()
   cur.execute("SELECT count(*) FROM axis_execution_jobs WHERE tenant_id=%s AND idempotency_key=%s",(TENANT_A,env.idempotency_key))
   self.assertEqual(cur.fetchone()[0],1)
   cur.execute("SELECT count(*) FROM axis_execution_outbox o JOIN axis_execution_jobs j ON j.id=o.job_id WHERE o.tenant_id=%s AND j.idempotency_key=%s",(TENANT_A,env.idempotency_key))
   self.assertEqual(cur.fetchone()[0],1)
  finally: conn.close()
 def test_tenant_rls_hides_other_tenant_rows(self):
  env_b=self.envelope(TENANT_B,ACTOR_B)
  self.queue_b.publish_with_outbox(env_b,{"event_type":"execution.requested","message_id":env_b.message_id})
  with self.queue_a.transaction() as (_,cur):
   cur.execute("SELECT count(*) FROM axis_execution_jobs WHERE tenant_id=%s",(TENANT_B,))
   self.assertEqual(cur.fetchone()[0],0)
 def test_audit_chain_sequence_and_replay_idempotency(self):
  request="audit-"+uuid.uuid4().hex; correlation="corr-"+uuid.uuid4().hex
  payload={"message_id":"audit-message-"+uuid.uuid4().hex}
  self.audit_a.append(tenant_id=TENANT_A,actor_id=ACTOR_A,request_id=request,
   correlation_id=correlation,event_type="execution.completed",payload=payload)
  self.audit_a.append(tenant_id=TENANT_A,actor_id=ACTOR_A,request_id=request,
   correlation_id=correlation,event_type="execution.completed",payload=payload)
  with self.audit_a.transaction() as (_,cur):
   cur.execute("SELECT count(*),min(sequence),max(sequence) FROM axis_tenant_audit_events WHERE tenant_id=%s AND request_id=%s",(TENANT_A,request))
   count,lo,hi=cur.fetchone()
   self.assertEqual(count,1); self.assertEqual(lo,hi)
 def test_retry_re_signs_envelope_and_increments_attempt(self):
  env=self.envelope()
  self.queue_a.publish_with_outbox(env,{"event_type":"execution.requested","message_id":env.message_id})
  leased=self.queue_a.receive(visibility_timeout_seconds=60)
  self.queue_a.retry(leased.message_id,delay_seconds=1,reason_code="integration_retry")
  with self.queue_a.transaction() as (_,cur):
   cur.execute("SELECT attempt,status FROM axis_execution_jobs WHERE tenant_id=%s AND message_id=%s",(TENANT_A,env.message_id))
   attempt,status=cur.fetchone()
   self.assertEqual(attempt,2); self.assertEqual(status,"retry_wait")
 def test_wrong_tenant_context_cannot_publish_envelope(self):
  env=self.envelope(TENANT_B,ACTOR_B)
  with self.assertRaises(PermissionError):
   self.queue_a.publish_with_outbox(env,{"event_type":"execution.requested"})
if __name__=="__main__": unittest.main()
