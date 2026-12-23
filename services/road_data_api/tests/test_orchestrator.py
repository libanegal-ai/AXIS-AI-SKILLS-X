import sys, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ["services/secure-runtime/src","services/identity/src","services/road_asset_identity/src","services/road_data_intelligence/src","services/road_data_repository/src","services/road_data_api/src"]: sys.path.insert(0,str(ROOT/p))
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from orchestrator import RoadVehicleDataOrchestrator, RoadDataAPIError
TENANT=str(uuid.uuid4()); ACCOUNT=str(uuid.uuid4()); NOW=1766448000
class Assets:
 def __init__(self,exists=True): self.exists=exists; self.calls=[]
 def get_asset(self,**kw): self.calls.append(kw); return {"asset_ref":kw["asset_ref"],"identity_state":"SUPPLIED_UNVERIFIED"} if self.exists else None
class Pipeline:
 def __init__(self): self.calls=[]
 def process(self,**kw):
  self.calls.append(kw); p=kw["payload"]
  return {"tenant_id":TENANT,"asset_ref":p["asset_ref"],"request_id":p["request_id"],"payload_sha256":"a"*64,"status":"processed","quality":{"received":1},"permission":{"status":"caller_declared_granted","verification":"NOT_INDEPENDENTLY_VERIFIED"}}
class Repository:
 def __init__(self): self.puts=[]; self.batch=None
 def batch_put(self,**kw): self.puts.append(kw); return {"persisted":True,"idempotent_replay":False}
 def batch_get(self,**kw): return self.batch
 def batch_list(self,**kw): return []
 def evidence_register(self,**kw): return kw["evidence_ref"]
class OrchestratorTests(unittest.TestCase):
 def setUp(self):
  self.p=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),("road.asset.read","road.data.ingest","road.data.persist","road.data.read"),NOW,True)
  self.a=Assets(); self.pipe=Pipeline(); self.repo=Repository(); self.api=RoadVehicleDataOrchestrator(asset_identity=self.a,pipeline=self.pipe,repository=self.repo)
  self.payload={"request_id":"r-1","asset_ref":"asset-1","source":{},"permission":{},"purpose":"vehicle_intelligence","observations":[]}
 def test_ingest_sequence_and_persist(self):
  out=self.api.ingest_vehicle_data(principal=self.p,now=NOW,payload=self.payload); self.assertTrue(out["persisted"]); self.assertEqual(len(self.a.calls),1); self.assertEqual(len(self.pipe.calls),1); self.assertEqual(len(self.repo.puts),1)
 def test_asset_must_exist_before_pipeline(self):
  self.a.exists=False
  with self.assertRaises(RoadDataAPIError): self.api.ingest_vehicle_data(principal=self.p,now=NOW,payload=self.payload)
  self.assertEqual(self.pipe.calls,[]); self.assertEqual(self.repo.puts,[])
 def test_extra_top_level_field_rejected(self):
  with self.assertRaises(RoadDataAPIError): self.api.ingest_vehicle_data(principal=self.p,now=NOW,payload={**self.payload,"tenant_id":TENANT})
 def test_cross_tenant_pipeline_result_rejected(self):
  self.pipe.process=lambda **kw:{"tenant_id":str(uuid.uuid4()),"asset_ref":"asset-1"}
  with self.assertRaises(RoadDataAPIError): self.api.ingest_vehicle_data(principal=self.p,now=NOW,payload=self.payload)
  self.assertEqual(self.repo.puts,[])
 def test_read_checks_asset_exists(self):
  self.a.exists=False
  with self.assertRaises(RoadDataAPIError): self.api.list_vehicle_data(principal=self.p,now=NOW,asset_ref="asset-1")
 def test_evidence_requires_batch_and_matching_asset(self):
  with self.assertRaises(RoadDataAPIError): self.api.register_evidence_metadata(principal=self.p,now=NOW,evidence_ref="ev",request_id="missing",asset_ref="asset-1",evidence_type="report",object_key="tenant/a",sha256="a"*64,provenance={},permission_ref="perm")
  self.repo.batch={"batch":("r-1","other-asset")}
  with self.assertRaises(RoadDataAPIError): self.api.register_evidence_metadata(principal=self.p,now=NOW,evidence_ref="ev",request_id="r-1",asset_ref="asset-1",evidence_type="report",object_key="tenant/a",sha256="a"*64,provenance={},permission_ref="perm")
 def test_no_data_permission_denied_by_pipeline(self):
  self.pipe.process=lambda **kw: (_ for _ in ()).throw(PolicyDenied("denied"))
  with self.assertRaises(PolicyDenied): self.api.ingest_vehicle_data(principal=self.p,now=NOW,payload=self.payload)
if __name__=="__main__": unittest.main()
