import sys, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ["services/secure-runtime/src","services/identity/src","services/road_maintenance/src"]: sys.path.insert(0,str(ROOT/p))
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from engine import RoadVehiclePredictiveMaintenanceEngine, MaintenanceSignalError
TENANT=str(uuid.uuid4()); ACCOUNT=str(uuid.uuid4()); NOW=1766448000
class PredictiveMaintenanceTests(unittest.TestCase):
 def setUp(self):
  self.principal=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),("road.maintenance.predict",),NOW,True)
  self.engine=RoadVehiclePredictiveMaintenanceEngine()
  self.observations=[{"field":"voltage","canonical_value":str(v),"canonical_unit":"V","observed_at_utc":f"2026-12-{d:02d}T00:00:00Z","status":"normalised"} for d,v in [(1,12.0),(2,12.8),(3,13.6),(4,14.4)]]
  self.policy={"policy_ref":"voltage-rise","field":"voltage","unit":"V","minimum_samples":3,"minimum_span_seconds":86400,"maximum_gap_seconds":172800,"direction":"increasing","maximum_rate_per_day":"0.5","severity":"review_required","rationale":"Operator-approved trend review policy"}
  self.pack={"policy_pack_ref":"road-maint-1","version":"1.0.0","policies":[self.policy]}
 def assess(self,observations=None,pack=None,principal=None):
  return self.engine.assess(principal=principal or self.principal,now=NOW,asset_ref="vehicle-1",observations=self.observations if observations is None else observations,policy_pack=self.pack if pack is None else pack)
 def test_rising_trend_creates_review_signal(self):
  out=self.assess(); self.assertEqual(out["status"],"review_required"); self.assertEqual(len(out["maintenance_review_signals"]),1)
 def test_insufficient_samples_are_not_called_healthy(self):
  self.assertEqual(self.assess(observations=self.observations[:2])["policy_coverage"][0]["status"],"insufficient_samples")
 def test_below_configured_rate_does_not_trigger(self):
  obs=[{**x,"canonical_value":str(12.0+i*0.01)} for i,x in enumerate(self.observations)]
  self.assertEqual(self.assess(observations=obs)["status"],"no_configured_trend_signal")
 def test_decreasing_direction_is_respected(self):
  policy={**self.policy,"direction":"decreasing"}
  obs=[{**x,"canonical_value":str(15-i)} for i,x in enumerate(self.observations)]
  self.assertEqual(self.assess(observations=obs,pack={**self.pack,"policies":[policy]})["status"],"review_required")
 def test_unit_mismatch_yields_insufficient_samples(self):
  obs=[{**x,"canonical_unit":"mV"} for x in self.observations]
  self.assertEqual(self.assess(observations=obs)["policy_coverage"][0]["available_samples"],0)
 def test_duplicate_policy_refs_rejected(self):
  with self.assertRaises(MaintenanceSignalError): self.assess(pack={**self.pack,"policies":[self.policy,self.policy]})
 def test_invalid_policy_bounds_rejected(self):
  with self.assertRaises(MaintenanceSignalError): self.assess(pack={**self.pack,"policies":[{**self.policy,"minimum_samples":2}]})
 def test_permission_denied(self):
  denied=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),(),NOW,True)
  with self.assertRaises(PolicyDenied): self.assess(principal=denied)
 def test_context_tenant_mismatch_rejected(self):
  other=AuthenticatedPrincipal(ACCOUNT,str(uuid.uuid4()),ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),("road.maintenance.predict",),NOW,True)
  with self.assertRaises(MaintenanceSignalError): self.assess(principal=other)
if __name__=="__main__": unittest.main()
