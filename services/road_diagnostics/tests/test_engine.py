import sys, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ["services/secure-runtime/src","services/identity/src","services/road_diagnostics/src"]: sys.path.insert(0,str(ROOT/p))
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from engine import RoadVehicleDiagnosticEngine, DiagnosticError
TENANT=str(uuid.uuid4()); ACCOUNT=str(uuid.uuid4()); NOW=1766448000
class DiagnosticTests(unittest.TestCase):
 def setUp(self):
  self.principal=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),("road.diagnostics.run",),NOW,True)
  self.engine=RoadVehicleDiagnosticEngine()
  self.observations=[{"field":"temperature","canonical_value":"85","canonical_unit":"°C","status":"normalised"}]
  self.pack={"rule_pack_ref":"pack-1","version":"1.0.0","rules":[{"rule_ref":"temp-review","field":"temperature","unit":"°C","minimum":None,"maximum":"70","severity":"review_required","rationale":"Operator-approved contextual review limit"}]}
 def assess(self, observations=None, pack=None, principal=None):
  return self.engine.assess(principal=principal or self.principal,now=NOW,asset_ref="vehicle-1",observations=self.observations if observations is None else observations,rule_pack=self.pack if pack is None else pack)
 def test_configured_limit_creates_review_signal(self):
  out=self.assess(); self.assertEqual(out["status"],"review_required"); self.assertEqual(out["configured_range_matches"],1)
 def test_no_matching_rule_does_not_claim_diagnosis(self):
  out=self.assess(observations=[{"field":"speed","canonical_value":"40","canonical_unit":"km/h","status":"normalised"}]); self.assertEqual(out["status"],"no_configured_rule_findings")
 def test_no_default_thresholds(self):
  out=self.assess(pack={"rule_pack_ref":"empty","version":"1.0","rules":[]}); self.assertEqual(out["status"],"no_configured_rule_findings")
 def test_unit_mismatch_is_reported_not_converted(self):
  out=self.assess(observations=[{"field":"temperature","canonical_value":"85","canonical_unit":"F","status":"normalised"}]); self.assertEqual(out["findings"][0]["code"],"RULE_UNIT_MISMATCH")
 def test_unsupported_unit_is_unassessable(self):
  out=self.assess(observations=[{"field":"temperature","canonical_value":None,"canonical_unit":None,"status":"unsupported_unit"}]); self.assertEqual(out["findings"][0]["code"],"UNASSESSABLE_UNIT")
 def test_rejects_inverted_range(self):
  bad={**self.pack,"rules":[{**self.pack["rules"][0],"minimum":"90","maximum":"70"}]}
  with self.assertRaises(DiagnosticError): self.assess(pack=bad)
 def test_rejects_duplicate_rule_refs(self):
  rule=self.pack["rules"][0]; bad={**self.pack,"rules":[rule,rule]}
  with self.assertRaises(DiagnosticError): self.assess(pack=bad)
 def test_permission_denied(self):
  denied=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),(),NOW,True)
  with self.assertRaises(PolicyDenied): self.assess(principal=denied)
 def test_rejects_cross_tenant_identity(self):
  other=AuthenticatedPrincipal(ACCOUNT,str(uuid.uuid4()),ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),("road.diagnostics.run",),NOW,True)
  with self.assertRaises(DiagnosticError): self.assess(principal=other)
if __name__=="__main__": unittest.main()
