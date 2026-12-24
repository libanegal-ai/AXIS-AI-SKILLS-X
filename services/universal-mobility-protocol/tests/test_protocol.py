import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from protocol import Capability,CapabilityNegotiator,AsyncMobilityJobService,ProtocolError
TENANT="123e4567-e89b-42d3-a456-426614174000"
class Store:
 def __init__(self):self.jobs={};self.events=[]
 def job(self,t,a,k):return self.jobs.get((t,a,k)) or next((v for v in self.jobs.values() if v.job_id==k),None)
 def create(self,j,e):self.jobs[(j.tenant_id,j.actor_id,j.idempotency_key)]=j;self.events.append(e);return True
 def transition(self,old,new,e):self.jobs[(new.tenant_id,new.actor_id,new.idempotency_key)]=new;self.events.append(e);return True
class ProtocolTests(unittest.TestCase):
 def setUp(self):
  self.cap=Capability("provider-a","axis.mobility.read","1.2.0",("road_automotive",),("asset.read","event.read"),"mobility:read",512)
  self.store=Store()
  self.neg=CapabilityNegotiator(capability_lookup=lambda t,p:[self.cap],authorize=lambda *a:True)
  self.svc=AsyncMobilityJobService(capability_lookup=lambda t,p:self.cap,authorize=lambda *a:True,
   approval_check=lambda *a:True,job_get=self.store.job,commit_job_bundle=self.store.create,
   commit_transition_bundle=self.store.transition)
 def test_capability_negotiation_selects_shared_profile(self):
  x=self.neg.negotiate(tenant_id=TENANT,actor_id="a1",provider_id="provider-a",
   consumer_profiles={"axis.mobility.read":["1.2.0"]},domains=["road_automotive"],operations=["asset.read"])
  self.assertEqual(x["operations"],["asset.read"])
 def test_negotiation_requires_authorised_common_capability(self):
  n=CapabilityNegotiator(capability_lookup=lambda *a:[self.cap],authorize=lambda *a:False)
  with self.assertRaises(ProtocolError):n.negotiate(tenant_id=TENANT,actor_id="a1",provider_id="provider-a",consumer_profiles={"axis.mobility.read":["1.2.0"]},domains=["road_automotive"],operations=["asset.read"])
 def test_invocation_creates_accepted_job(self):
  j,created=self.svc.create_invocation(job_id="job-1",tenant_id=TENANT,actor_id="a1",provider_id="provider-a",operation="asset.read",idempotency_key="key-1",payload={"asset":"A"},approval_ref="approval-1")
  self.assertTrue(created);self.assertEqual(j.status,"accepted")
  self.assertEqual(len(self.store.events[0]["event_id"]),36)
  self.assertRegex(self.store.events[0]["occurred_at"],r"^\\d{4}-\\d{2}-\\d{2}T")
 def test_invocation_requires_approval(self):
  s=AsyncMobilityJobService(capability_lookup=lambda *a:self.cap,authorize=lambda *a:True,approval_check=lambda *a:False,job_get=self.store.job,commit_job_bundle=self.store.create,commit_transition_bundle=self.store.transition)
  with self.assertRaises(ProtocolError):s.create_invocation(job_id="j",tenant_id=TENANT,actor_id="a",provider_id="provider-a",operation="asset.read",idempotency_key="k",payload={},approval_ref="approval")
 def test_idempotency_replay(self):
  args=dict(job_id="job-1",tenant_id=TENANT,actor_id="a1",provider_id="provider-a",operation="asset.read",idempotency_key="key-1",payload={"asset":"A"},approval_ref="approval-1")
  self.svc.create_invocation(**args);j,created=self.svc.create_invocation(**args)
  self.assertFalse(created);self.assertEqual(j.job_id,"job-1");self.assertEqual(len(self.store.events),1)
 def test_idempotency_conflict(self):
  args=dict(job_id="job-1",tenant_id=TENANT,actor_id="a1",provider_id="provider-a",operation="asset.read",idempotency_key="key-1",payload={"asset":"A"},approval_ref="approval-1")
  self.svc.create_invocation(**args)
  with self.assertRaises(ProtocolError):self.svc.create_invocation(**{**args,"payload":{"asset":"B"}})
 def test_state_machine_and_human_cancel(self):
  j,_=self.svc.create_invocation(job_id="job-1",tenant_id=TENANT,actor_id="a1",provider_id="provider-a",operation="asset.read",idempotency_key="key-1",payload={},approval_ref="approval-1")
  j=self.svc.transition(tenant_id=TENANT,actor_id="a1",job_id=j.job_id,target="running",event_id="event-1")
  j=self.svc.transition(tenant_id=TENANT,actor_id="a1",job_id=j.job_id,target="cancel_requested",event_id="event-2",approval_ref="cancel-approval")
  j=self.svc.transition(tenant_id=TENANT,actor_id="a1",job_id=j.job_id,target="cancelled",event_id="event-3",approval_ref="cancel-approval")
  self.assertEqual(j.status,"cancelled")
 def test_transition_rejects_non_uuid_tenant(self):
  j,_=self.svc.create_invocation(job_id="job-1",tenant_id=TENANT,actor_id="a1",provider_id="provider-a",operation="asset.read",idempotency_key="key-1",payload={},approval_ref="approval-1")
  with self.assertRaises(ProtocolError):
   self.svc.transition(tenant_id="tenant-other",actor_id="a1",job_id=j.job_id,target="running",event_id="event-1")
 def test_terminal_state_cannot_reopen(self):
  j,_=self.svc.create_invocation(job_id="job-1",tenant_id=TENANT,actor_id="a1",provider_id="provider-a",operation="asset.read",idempotency_key="key-1",payload={},approval_ref="approval-1")
  j=self.svc.transition(tenant_id=TENANT,actor_id="a1",job_id=j.job_id,target="failed",event_id="event-1",error_code="provider.error")
  with self.assertRaises(ProtocolError):self.svc.transition(tenant_id=TENANT,actor_id="a1",job_id=j.job_id,target="running",event_id="event-2")
if __name__=="__main__":unittest.main()
