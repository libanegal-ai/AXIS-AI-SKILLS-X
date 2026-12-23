import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"distributed-runtime"/"src"))
from contracts import ExecutionEnvelope
from envelope import HMACEnvelopeSigner,canonical_bytes
from dispatcher import ExecutionDispatcher,DispatchDenied
from worker import WorkerProcessor

class FakeQueue:
 def __init__(self): self.items={}; self.acked=[]; self.retried=[]; self.dlq=[]; self.outbox=[]
 def publish_with_outbox(self,e,event): self.items[e.message_id]=e; self.outbox.append(dict(event))
 def receive(self,visibility_timeout_seconds): return next(iter(self.items.values()),None)
 def acknowledge(self,m): self.acked.append(m); self.items.pop(m,None)
 def retry(self,m,delay_seconds,reason_code): self.retried.append((m,delay_seconds,reason_code))
 def dead_letter(self,m,reason_code): self.dlq.append((m,reason_code)); self.items.pop(m,None)
class FakeIdempotency:
 def __init__(self): self.states={}; self.results={}
 def begin(self,t,k,m):
  key=(t,k); state=self.states.get(key)
  if state=="completed": return "completed"
  if state=="in_progress": return "in_progress"
  self.states[key]="in_progress"; return "started"
 def complete(self,t,k,m,result): self.states[(t,k)]="completed"; self.results[(t,k)]=dict(result)
 def fail(self,t,k,m,reason): self.states[(t,k)]="failed"
class FakeAudit:
 def __init__(self): self.events=[]; self.fail=False
 def append(self,**e):
  if self.fail: raise RuntimeError("audit unavailable")
  self.events.append(e)
class DistributedRuntimeTests(unittest.TestCase):
 def setUp(self):
  self.key=b"K"*32; self.signer=HMACEnvelopeSigner(self.key); self.queue=FakeQueue()
  self.audit=FakeAudit(); self.ids=FakeIdempotency(); self.now=10000
  self.dispatcher=ExecutionDispatcher(self.queue,self.signer,lambda req:True,clock=lambda:self.now)
 def submit(self,**kw):
  defaults=dict(tenant_id="tenant-a",actor_id="actor-a",request_id="req-a",correlation_id="corr-a",
   skill_id="axis.foundational.mobility-data-interpretation",skill_version="0.1.0",
   environment="test",idempotency_key="idem-a",payload={"data":{"speed":10}})
  defaults.update(kw); return self.dispatcher.submit(**defaults)
 def worker(self,execute=None,max_attempts=3):
  return WorkerProcessor(self.queue,self.ids,self.audit,self.signer,
   execute or (lambda e:{"ok":True}),max_attempts=max_attempts,retry_delay_seconds=7)
 def test_dispatch_authorizes_before_publish(self):
  e=self.submit(); self.assertIn(e.message_id,self.queue.items); self.assertEqual(self.queue.outbox[0]["event_type"],"execution.requested")
 def test_dispatch_denied_does_not_publish(self):
  d=ExecutionDispatcher(self.queue,self.signer,lambda req:False,clock=lambda:self.now)
  with self.assertRaises(DispatchDenied): d.submit(tenant_id="t",actor_id="a",request_id="r",correlation_id="c",skill_id="axis.foundational.test-skill",skill_version="1.0.0",environment="test",idempotency_key="i",payload={})
  self.assertEqual(self.queue.items,{})
 def test_dispatch_rejects_invalid_ttl(self):
  with self.assertRaises(Exception): self.submit(ttl_seconds=901)
 def test_worker_executes_and_acknowledges_after_audit(self):
  e=self.submit(); self.assertEqual(self.worker().process(e,now=self.now),"completed")
  self.assertEqual(self.queue.acked,[e.message_id]); self.assertEqual(self.ids.states[("tenant-a","idem-a")],"completed")
  self.assertEqual(self.audit.events[-1]["event_type"],"execution.completed")
 def test_duplicate_completed_message_not_reexecuted(self):
  e=self.submit(); calls=[]; w=self.worker(lambda x:calls.append(x) or {"ok":True})
  self.assertEqual(w.process(e,now=self.now),"completed")
  self.assertEqual(w.process(e,now=self.now),"duplicate_acknowledged"); self.assertEqual(len(calls),1)
 def test_invalid_signature_dead_lettered(self):
  e=self.submit(); bad=ExecutionEnvelope(**{**e.__dict__,"signature":"0"*64})
  self.assertEqual(self.worker().process(bad,now=self.now),"dead_lettered")
  self.assertEqual(self.queue.dlq[-1][1],"invalid_or_untrusted_envelope")
 def test_expired_envelope_dead_lettered(self):
  e=self.submit(); self.assertEqual(self.worker().process(e,now=e.expires_at),"dead_lettered")
 def test_envelope_tampering_detected(self):
  e=self.submit(); bad=ExecutionEnvelope(**{**e.__dict__,"tenant_id":"tenant-b"})
  self.assertEqual(self.worker().process(bad,now=self.now),"dead_lettered")
 def test_idempotency_in_progress_defers(self):
  e=self.submit(); self.ids.states[("tenant-a","idem-a")]="in_progress"
  self.assertEqual(self.worker().process(e,now=self.now),"deferred")
  self.assertEqual(self.queue.retried[-1][2],"idempotency_in_progress")
 def test_handler_failure_retries(self):
  e=self.submit(); w=self.worker(lambda x:(_ for _ in ()).throw(ValueError("secret details")))
  self.assertEqual(w.process(e,now=self.now),"retry_scheduled")
  self.assertEqual(self.queue.retried[-1][2],"execution_failed")
  self.assertNotIn("secret details",str(self.audit.events))
 def test_max_attempts_routes_to_dlq(self):
  e=self.submit(); e=ExecutionEnvelope(**{**e.__dict__,"attempt":3})
  unsigned=ExecutionEnvelope(**{**e.__dict__,"signature":""})
  e=ExecutionEnvelope(**{**unsigned.__dict__,"signature":self.signer.sign(canonical_bytes(unsigned))})
  self.assertEqual(self.worker(lambda x:(_ for _ in ()).throw(ValueError()),max_attempts=3).process(e,now=self.now),"dead_lettered")
 def test_audit_unavailable_prevents_ack(self):
  e=self.submit(); self.audit.fail=True
  self.assertEqual(self.worker().process(e,now=self.now),"deferred_audit_unavailable")
  self.assertEqual(self.queue.acked,[])
 def test_wrong_environment_rejected_by_envelope_policy(self):
  e=self.submit(); bad=ExecutionEnvelope(**{**e.__dict__,"environment":"prod"})
  self.assertEqual(self.worker().process(bad,now=self.now),"dead_lettered")
 def test_retry_policy_must_be_positive(self):
  with self.assertRaises(ValueError): WorkerProcessor(self.queue,self.ids,self.audit,self.signer,lambda e:{},max_attempts=0)
 def test_publish_contains_tenant_bound_envelope(self):
  e=self.submit(); self.assertEqual(e.tenant_id,"tenant-a"); self.assertEqual(e.actor_id,"actor-a")
 def test_skill_version_is_bound_by_signature(self):
  e=self.submit(); bad=ExecutionEnvelope(**{**e.__dict__,"skill_version":"9.9.9"})
  self.assertEqual(self.worker().process(bad,now=self.now),"dead_lettered")
 def test_bad_skill_id_rejected(self):
  e=self.submit(skill_id="bad")
  self.assertEqual(self.worker().process(e,now=self.now),"dead_lettered")
 def test_ttl_too_long_rejected_by_worker(self):
  e=self.submit()
  unsigned=ExecutionEnvelope(**{**e.__dict__,"expires_at":e.issued_at+2000,"signature":""})
  bad=ExecutionEnvelope(**{**unsigned.__dict__,"signature":self.signer.sign(canonical_bytes(unsigned))})
  self.assertEqual(self.worker().process(bad,now=self.now),"dead_lettered")
if __name__=="__main__": unittest.main()
