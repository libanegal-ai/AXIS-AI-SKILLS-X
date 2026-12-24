import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
sys.path.insert(0,str(ROOT/"services"/"developer-api"/"src"))
from gateway import DeveloperAPIGateway
from security import ExecutionContext,SkillDescriptor,SecureSkillRuntime,PolicyDenied

class Principal:
 account_id="acct-a"
 def __init__(self,ctx): self.context=ctx
class GatewayTests(unittest.TestCase):
 def setUp(self):
  self.ctx=ExecutionContext("tenant-a","acct-a","req-1","corr-1",("skills.execute",),("internal",),"test")
  self.principal=Principal(self.ctx); self.store={}; self.audit_events=[]
  self.descriptor=SkillDescriptor("axis.test.echo","1.0.0","approved_for_testing",False,("skills.execute",),("internal",),"low",False)
  self.runtime=SecureSkillRuntime(environment="test",schema_validator=lambda s,p:isinstance(p,dict),audit_sink=lambda e:True)
  self.gateway=DeveloperAPIGateway(
   authenticate=lambda t,tenant,req:self.principal,
   registry_lookup=lambda sid,v:{"descriptor":self.descriptor} if sid=="axis.test.echo" and v=="1.0.0" else None,
   authorizer=lambda p,r,n:True,runtime=self.runtime,
   handler_lookup=lambda sid,v:lambda p,c:{"echo":p["value"]},
   schema_lookup=lambda sid,v:{"input":{},"output":{}},
   idempotency_get=lambda t,a,k:self.store.get((t,a,k)),
   idempotency_put=lambda t,a,k,d,r:self.store.setdefault((t,a,k),r)==r,
   audit=lambda e:self.audit_events.append(dict(e)) or True,clock=lambda:1000)
 def call(self,**overrides):
  args=dict(bearer_token="verified-by-host",tenant_id="tenant-a",request_id="req-1",correlation_id="corr-1",
   skill_id="axis.test.echo",version="1.0.0",idempotency_key="idempotency-key-0001",payload={"value":"hello"},environment="test")
  args.update(overrides);return self.gateway.execute(**args)
 def test_executes_registered_skill(self):
  r=self.call();self.assertEqual(r.status,200);self.assertEqual(r.body["result"],{"echo":"hello"})
 def test_replays_same_idempotent_result(self):
  a=self.call();b=self.call()
  self.assertEqual(a.body,b.body);self.assertEqual(len([x for x in self.audit_events if x["event"].endswith("result_ready")]),1)
 def test_idempotency_conflict_for_changed_payload(self):
  self.call();r=self.call(payload={"value":"different"})
  self.assertEqual(r.status,409)
 def test_tenant_context_mismatch_denied(self):
  r=self.call(tenant_id="tenant-b");self.assertEqual(r.status,403)
 def test_missing_skill_404(self):
  r=self.call(skill_id="axis.unknown.skill");self.assertEqual(r.status,404)
 def test_invalid_key_rejected(self):
  r=self.call(idempotency_key="bad");self.assertEqual(r.status,400)
 def test_invalid_payload_rejected(self):
  r=self.call(payload={"x":float("nan")});self.assertEqual(r.status,413)
 def test_authorization_denied(self):
  self.gateway.authorizer=lambda *a:False
  self.assertEqual(self.call().status,403)
 def test_runtime_denial_is_not_leaked(self):
  self.descriptor=SkillDescriptor("axis.test.echo","1.0.0","draft",False,("skills.execute",),("internal",),"low",False,True)
  self.assertEqual(self.call().status,403)
 def test_audit_failure_fails_closed(self):
  self.gateway.audit=lambda e:False
  self.assertEqual(self.call().status,500)
 def test_registry_version_binding(self):
  self.gateway.registry_lookup=lambda sid,v:{"descriptor":SkillDescriptor(sid,"9.9.9","approved_for_testing",False,(),("internal",),"low",False)}
  self.assertEqual(self.call().status,403)

 def test_configured_orchestrator_is_mandatory_execution_path(self):
  calls=[]
  class Orchestrator:
   def execute(self,**kw):
    calls.append(kw)
    return {"reservation_id":"reservation-1","policy_decision":"allow",
            "execution":{"sandbox_status":"succeeded"},"quota_status":"settled"}
  self.gateway.orchestrator=Orchestrator()
  self.gateway.registry_lookup=lambda *a:(_ for _ in ()).throw(AssertionError("legacy registry path must be bypassed"))
  response=self.call()
  self.assertEqual(response.status,200)
  self.assertEqual(response.body["result"]["reservation_id"],"reservation-1")
  self.assertEqual(len(calls),1)
  self.assertEqual(calls[0]["skill_id"],"axis.test.echo")

if __name__=="__main__":unittest.main()
