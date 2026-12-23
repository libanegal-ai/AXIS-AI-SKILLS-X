import os,time,uuid,unittest
try:
 import nats
except ImportError:
 nats=None
try:
 import pg8000.dbapi
except ImportError:
 pg8000=None
from contracts import ExecutionEnvelope
from envelope import HMACEnvelopeSigner,canonical_bytes
from postgres_adapter import PostgresQueueAdapter,PostgresIdempotencyStore,PostgresDurableAudit,PostgresOutboxStore
from nats_jetstream import NatsJetStreamOutboxRelay,NatsJetStreamWorker

@unittest.skipUnless(nats and pg8000 and os.getenv("AXIS_NATS_URL") and os.getenv("AXIS_PG_HOST"),
 "PostgreSQL and NATS JetStream integration services not configured")
class NatsJetStreamLiveTests(unittest.IsolatedAsyncioTestCase):
 async def asyncSetUp(self):
  self.nc=await nats.connect(os.environ["AXIS_NATS_URL"])
  self.signer=HMACEnvelopeSigner(b"N"*32)
  def runtime_connect():
   return pg8000.dbapi.connect(user=os.environ["AXIS_PG_USER"],password=os.environ["AXIS_PG_PASSWORD"],
    host=os.environ["AXIS_PG_HOST"],port=int(os.getenv("AXIS_PG_PORT","5432")),database=os.environ["AXIS_PG_DATABASE"])
  def admin_connect():
   return pg8000.dbapi.connect(user=os.environ["AXIS_PG_ADMIN_USER"],password=os.environ["AXIS_PG_ADMIN_PASSWORD"],
    host=os.environ["AXIS_PG_HOST"],port=int(os.getenv("AXIS_PG_PORT","5432")),database=os.environ["AXIS_PG_DATABASE"])
  self.runtime_connect=runtime_connect
  self.context_secret=bytes.fromhex(os.environ['AXIS_PG_CONTEXT_SECRET'])
  tenant,actor=str(uuid.uuid4()),str(uuid.uuid4())
  admin=admin_connect()
  try:
   cur=admin.cursor(); suffix=uuid.uuid4().hex
   cur.execute("INSERT INTO axis_accounts(id,email,display_name,password_hash) VALUES (%s,%s,%s,%s)",
    (actor,"nats-"+suffix+"@example.invalid","Synthetic NATS Actor","test-only-not-a-password-hash"))
   cur.execute("INSERT INTO axis_tenants(id,tenant_key,name) VALUES (%s,%s,%s)",
    (tenant,"n-"+suffix[:24],"Synthetic NATS Tenant"))
   admin.commit()
  except Exception:
   admin.rollback(); raise
  finally: admin.close()
  self.tenant,self.actor=tenant,actor
  suffix=uuid.uuid4().hex[:8]
  self.worker_id="nats-worker-"+suffix
  self.durable="axis-worker-"+suffix
  self.queue=PostgresQueueAdapter(runtime_connect,tenant_id=tenant,actor_id=actor,worker_id=self.worker_id,signer=self.signer,context_secret=self.context_secret)
  self.ids=PostgresIdempotencyStore(runtime_connect,tenant_id=tenant,actor_id=actor,context_secret=self.context_secret)
  self.audit=PostgresDurableAudit(runtime_connect,tenant_id=tenant,actor_id=actor,context_secret=self.context_secret)
  self.outbox=PostgresOutboxStore(runtime_connect,tenant_id=tenant,actor_id=actor,relay_id="relay-"+suffix,context_secret=self.context_secret)
 async def asyncTearDown(self):
  await self.nc.close()
 def envelope(self):
  now=int(time.time())
  unsigned=ExecutionEnvelope("msg-"+uuid.uuid4().hex,self.tenant,self.actor,"req-"+uuid.uuid4().hex,
   "corr-"+uuid.uuid4().hex,"axis.foundational.mobility-data-interpretation","0.1.0",
   "test",now,now+300,1,"idem-"+uuid.uuid4().hex,{"payload":{"demo":True}},"")
  return ExecutionEnvelope(**{**unsigned.__dict__,"signature":self.signer.sign(canonical_bytes(unsigned))})
 async def test_postgres_outbox_to_nats_jetstream_to_worker(self):
  env=self.envelope()
  self.queue.publish_with_outbox(env,{"event_type":"execution.requested","message_id":env.message_id})
  relay=NatsJetStreamOutboxRelay(self.nc,self.outbox)
  await relay.ensure_stream()
  self.assertTrue(await relay.relay_once())
  worker=NatsJetStreamWorker(self.nc,signer=self.signer,worker_id=self.worker_id,
   queue_factory=lambda e:self.queue,idempotency_factory=lambda e:self.ids,
   audit_factory=lambda e:self.audit,execute=lambda e:{"result":"nats-live-pass"},
   durable=self.durable)
  await worker.ensure_consumer()
  result=await worker.run_once(fetch_timeout=5)
  self.assertEqual(result,"completed")
  with self.queue.transaction() as (_,cur):
   cur.execute("SELECT status FROM axis_execution_jobs WHERE tenant_id=%s AND message_id=%s",(self.tenant,env.message_id))
   self.assertEqual(cur.fetchone()[0],"completed")
   cur.execute("SELECT published_at FROM axis_execution_outbox WHERE tenant_id=%s AND event_payload->>'message_id'=%s",(self.tenant,env.message_id))
   self.assertIsNotNone(cur.fetchone()[0])
   cur.execute("SELECT count(*) FROM axis_tenant_audit_events WHERE tenant_id=%s AND event_payload->>'message_id'=%s",(self.tenant,env.message_id))
   self.assertGreaterEqual(cur.fetchone()[0],1)
 async def test_retry_creates_new_signed_message_and_outbox_event(self):
  env=self.envelope()
  self.queue.publish_with_outbox(env,{"event_type":"execution.requested","message_id":env.message_id})
  self.assertEqual(self.queue.lease_message(env.message_id),"leased")
  self.queue.retry(env.message_id,delay_seconds=2,reason_code="test_retry")
  with self.queue.transaction() as (_,cur):
   cur.execute("SELECT message_id,attempt FROM axis_execution_jobs WHERE tenant_id=%s AND idempotency_key=%s",(self.tenant,env.idempotency_key))
   new_message_id,attempt=cur.fetchone()
   self.assertNotEqual(new_message_id,env.message_id); self.assertEqual(attempt,2)
   cur.execute("SELECT count(*) FROM axis_execution_outbox WHERE tenant_id=%s AND event_type=%s",(self.tenant,"execution.retry.2"))
   self.assertEqual(cur.fetchone()[0],1)
