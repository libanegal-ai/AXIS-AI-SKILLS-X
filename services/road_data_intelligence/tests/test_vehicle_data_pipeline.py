import sys, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/secure-runtime/src")); sys.path.insert(0,str(ROOT/"services/identity/src")); sys.path.insert(0,str(ROOT/"services/road_data_intelligence/src"))
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from vehicle_data_pipeline import RoadVehicleDataPipeline, VehicleDataError
TENANT=str(uuid.uuid4()); ACCOUNT=str(uuid.uuid4()); NOW=1766448000
class PipelineTests(unittest.TestCase):
 def setUp(self):
  self.principal=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),("road.data.ingest",),NOW,True)
  self.pipeline=RoadVehicleDataPipeline(); self.payload={"request_id":"req-1","asset_ref":"vehicle-001","source":{"source_type":"fleet_export","source_reference":"customer-system:export-1","captured_at":"2026-12-23T00:00:00Z"},"permission":{"status":"granted","reference":"customer-authorisation-1","permitted_purposes":["vehicle_intelligence"],"permitted_fields":["odometer","speed","temperature"]},"purpose":"vehicle_intelligence","observations":[{"field":"odometer","value":100,"unit":"mi","observed_at":"2026-12-22T10:00:00Z"},{"field":"speed","value":50,"unit":"mph","observed_at":"2026-12-22T10:01:00Z"}]}
 def run_pipeline(self,p=None,principal=None): return self.pipeline.process(principal=principal or self.principal,now=NOW,payload=p or self.payload)
 def test_authorised_ingestion_and_hash(self):
  out=self.run_pipeline(); self.assertEqual(out["tenant_id"],TENANT); self.assertEqual(len(out["payload_sha256"]),64); self.assertEqual(out["status"],"processed")
 def test_miles_converted_without_losing_source(self):
  out=self.run_pipeline(); obs=out["observations"][0]; self.assertEqual(obs["canonical_value"],"160.934400"); self.assertEqual(obs["source_unit"],"mi")
 def test_mph_converted(self): self.assertEqual(self.run_pipeline()["observations"][1]["canonical_value"],"80.467200")
 def test_unlisted_field_rejected(self):
  p=dict(self.payload); p["observations"]=[{"field":"driver_name","value":"A","unit":"text","observed_at":"2026-12-22T10:00:00Z"}]
  with self.assertRaises(VehicleDataError): self.run_pipeline(p)
 def test_permission_not_granted_rejected(self):
  p=dict(self.payload); p["permission"]={**p["permission"],"status":"pending"}
  with self.assertRaises(VehicleDataError): self.run_pipeline(p)
 def test_permission_purpose_mismatch_rejected(self):
  p=dict(self.payload); p["permission"]={**p["permission"],"permitted_purposes":["fleet_reporting"]}
  with self.assertRaises(VehicleDataError): self.run_pipeline(p)
 def test_unsupported_unit_preserved_and_flagged(self):
  p=dict(self.payload); p["observations"]=[{"field":"odometer","value":2,"unit":"furlong","observed_at":"2026-12-22T10:00:00Z"}]
  out=self.run_pipeline(p); self.assertIsNone(out["observations"][0]["canonical_value"]); self.assertEqual(out["quality"]["unsupported"],1)
 def test_duplicate_observation_flagged_not_removed(self):
  p=dict(self.payload); p["observations"]=[p["observations"][0],p["observations"][0]]
  out=self.run_pipeline(p); self.assertEqual(len(out["observations"]),2); self.assertEqual(out["quality"]["duplicates"],1)
 def test_timezone_required(self):
  p=dict(self.payload); p["observations"]=[{"field":"odometer","value":2,"unit":"km","observed_at":"2026-12-22T10:00:00"}]
  with self.assertRaises(VehicleDataError): self.run_pipeline(p)
 def test_non_finite_value_rejected(self):
  p=dict(self.payload); p["observations"]=[{"field":"odometer","value":float("nan"),"unit":"km","observed_at":"2026-12-22T10:00:00Z"}]
  with self.assertRaises(VehicleDataError): self.run_pipeline(p)
 def test_payload_cannot_select_tenant(self):
  p={**self.payload,"tenant_id":str(uuid.uuid4())}
  with self.assertRaises(VehicleDataError): self.run_pipeline(p)
 def test_missing_permission_denied_before_processing(self):
  p=AuthenticatedPrincipal(ACCOUNT,TENANT,self.principal.context,("tenant:viewer",),("road.data.read",),NOW,True)
  with self.assertRaises(PolicyDenied): self.run_pipeline(principal=p)
 def test_invalid_source_type_rejected(self):
  p=dict(self.payload); p["source"]={**p["source"],"source_type":"unknown_vendor"}
  with self.assertRaises(VehicleDataError): self.run_pipeline(p)
 def test_non_json_payload_rejected_for_digest(self):
  p=dict(self.payload); p["observations"]=[{"field":"odometer","value":1,"unit":"km","observed_at":"2026-12-22T10:00:00Z","record_reference":object()}]
  with self.assertRaises(VehicleDataError): self.run_pipeline(p)
if __name__=="__main__": unittest.main()
