import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from battery_api import BatteryAPI,BatteryPrincipal
class Repo:
 def passport_get(self,*a,**kw): return ({"serial":"declared"},None,None)
 def passport_put(self,*a): self.saved=a
 def evidence_list(self,*a,**kw): return []
 def evidence_register(self,*a,**kw): self.ev=kw; return kw["evidence_ref"]
 def regulatory_obligations_list(self,*a,**kw): return []
class Service:
 def execute(self,**kw): return {"run_id":"r1","verification_state":"not_verified","human_review_required":True}
class Tests(unittest.TestCase):
 def setUp(self):
  self.repo=Repo(); self.api=BatteryAPI(repository=self.repo,service=Service(),authenticate=lambda token,tenant,rid:BatteryPrincipal(tenant,"actor",frozenset({"battery.passport.read","battery.passport.write","battery.evidence.read","battery.evidence.register","battery.skills.execute","battery.regulatory.read"})))
 def call(self,method,path,body=None):
  return self.api.dispatch(bearer_token="signed-token",requested_tenant="tenant-1",method=method,path=path,body=body or {},request_id="req-1")
 def test_passport_read_and_write(self):
  self.assertEqual(self.call("GET","/v1/battery/assets/a1/passport").status,200)
  self.assertEqual(self.call("PUT","/v1/battery/assets/a1/passport",{"passport":{"serial":"x"}}).status,200)
 def test_evidence_register_is_metadata_only_and_unverified(self):
  out=self.call("POST","/v1/battery/assets/a1/evidence",{"evidence_ref":"ev1","evidence_type":"test","source_ref":"src","object_key":"opaque","sha256":"a"*64,"provenance":{}})
  self.assertEqual(out.status,201); self.assertEqual(out.body["verification_state"],"not_verified")
 def test_skill_execution_requires_payload(self):
  self.assertEqual(self.call("POST","/v1/battery/assets/a1/skills/AX-BAT-04/execute",{}).status,400)
  self.assertEqual(self.call("POST","/v1/battery/assets/a1/skills/AX-BAT-04/execute",{"skill_payload":{}}).status,200)
 def test_permissions_and_auth_fail_closed(self):
  api=BatteryAPI(repository=self.repo,service=Service(),authenticate=lambda *a:BatteryPrincipal("other","a",frozenset()))
  self.assertEqual(api.dispatch(bearer_token="t",requested_tenant="tenant-1",method="GET",path="/v1/battery/assets/a/passport").status,401)
  api=BatteryAPI(repository=self.repo,service=Service(),authenticate=lambda *a:BatteryPrincipal("tenant-1","a",frozenset()))
  self.assertEqual(api.dispatch(bearer_token="t",requested_tenant="tenant-1",method="GET",path="/v1/battery/assets/a/passport").status,403)
 def test_unknown_route(self): self.assertEqual(self.call("GET","/bad").status,404)
if __name__=="__main__": unittest.main()
