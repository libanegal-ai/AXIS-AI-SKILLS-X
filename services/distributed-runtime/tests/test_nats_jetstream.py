import asyncio,json,os,time,uuid,unittest
try:
 import nats
except ImportError:
 nats=None
try:
 import pg8000.dbapi
except ImportError:
 pg8000=None
from contracts import ExecutionEnvelope
from envelope import HMACEnvelopeSigner
from postgres_adapter import PostgresQueueAdapter,PostgresIdempotencyStore,PostgresDurableAudit,PostgresOutboxStore
from nats_jetstream import NatsJetStreamOutboxRelay,NatsJetStreamWorker

TENANT="10000000-0000-4000-8000-000000000001"
ACTOR="20000000-0000-4000-8000-000000000001"

@unittest.skipUnless(nats and pg8000 and os.getenv("AXIS_NATS_URL") and os.getenv("AXIS_PG_HOST"),
 "PostgreSQL and NATS JetStream integration services not configured")
class NatsJetStreamLiveTests(unittest.IsolatedAsyncioTestCase):
 async def asyncSetUp(self):
  self.nc=await nats.connect(os.environ["AXIS_NATS_URL"])
  self.signer=HMACEnvelopeSigner(b"N"*32)
  def connect():
   return pg8000.dbapi.connect(user=os.environ["AXIS_PG_USER"],password=os.environ["AXIS_PG_PASSWORD"],
    host=os.environ["AXIS_PG_HOST"],port=int(os.getenv("AXIS_PG_PORT","5432")),database=os.environ["AXIS_PG_DATABASE"])
  self.connect=connect
  suffix=uuid.uuid4().hex[:8]
  self.worker_id="nats-worker-"+suffix
  self.durable="axis-worker-"+suffix
  self.queue=PostgresQueueAdapter(connect,tenant_id=TENANT,actor_id=ACTOR,worker_id=self.worker_id,signer=self.signer)
  self.ids=PostgresIdempotencyStore(connect,tenant_id=TENANT,actor_id=ACTOR)
  self.audit=PostgresDurableAudit(connect,tenant_id=TENANT,actor_id=ACTOR)
  self.outbox=PostgresOutboxStore(connect,tenant_id=TENANT,actor_id=ACTOR,relay_id="relay-"+suffix)
 async def asyncTearDown(self):
  await self.nc.close()
 def envelope(self):
  now=int(time.time())
  unsigned=ExecutionEnvelope("msg-"+uuid.uuid4().hex,TENANT,ACTOR,"req-"+uuid.uuid4().hex,
   "corr-"+uuid.uuid4().hex,"axis.foundational.mobility-data-interpretation","0.1.0",
   "test",now,now+300,1,"idem-"+uuid.uuid4().hex,{"payload":{"demo":True}},"")
  from envelope import canonical_bytes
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
   cur.execute("SELECT status FROM axis_execution_jobs WHERE tenant_id=%s AND message_id=%s",(TENANT,env.message_id))
   self.assertEqual(cur.fetchone()[0],"completed")
   cur.execute("SELECT published_at FROM axis_execution_outbox WHERE tenant_id=%s AND event_payload->>'message_id'=%s",(TENANT,env.message_id))
   self.assertIsNotNone(cur.fetchone()[0])
   cur.execute("SELECT count(*) FROM axis_tenant_audit_events WHERE tenant_id=%s AND event_payload->>'message_id'=%s",(TENANT,env.message_id))
   self.assertGreaterEqual(cur.fetchone()[0],1)
 async def test_retry_creates_new_signed_message_and_outbox_event(self):
  env=self.envelope()
  self.queue.publish_with_outbox(env,{"event_type":"execution.requested","message_id":env.message_id})
  leased=self.queue.receive(visibility_timeout_seconds=60)
  self.queue.retry(leased.message_id,delay_seconds=2,reason_code="test_retry")
  with self.queue.transaction() as (_,cur):
   cur.execute("SELECT message_id,attempt FROM axis_execution_jobs WHERE tenant_id=%s AND idempotency_key=%s",(TENANT,env.idempotency_key))
   new_message_id,attempt=cur.fetchone()
   self.assertNotEqual(new_message_id,env.message_id); self.assertEqual(attempt,2)
   cur.execute("SELECT count(*) FROM axis_execution_outbox WHERE tenant_id=%s AND event_type=%s",(TENANT,"execution.retry.2"))
   self.assertEqual(cur.fetchone()[0],1)
