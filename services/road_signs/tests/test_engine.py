import sys, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ["services/secure-runtime/src","services/identity/src","services/road_signs/src"]:
    sys.path.insert(0,str(ROOT/p))
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from engine import RoadSignIntelligenceEngine, RoadSignError
TENANT=str(uuid.uuid4()); ACCOUNT=str(uuid.uuid4()); NOW=1766448000

class RoadSignTests(unittest.TestCase):
    def setUp(self):
        self.principal=AuthenticatedPrincipal(ACCOUNT,TENANT,
            ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),
            ("tenant:operator",),("road.signs.assess",),NOW,True)
        self.engine=RoadSignIntelligenceEngine()
        self.location={"latitude":9.56,"longitude":44.06,"location_source_ref":"survey-1"}
        self.observation={"condition":"damaged","urgency":"routine","observed_at_utc":"2026-12-23T10:00:00Z",
            "source_ref":"inspection-1","reporter_ref":"inspector-1","confidence":0.9,"notes":"Reflective surface damaged"}
    def assess(self, **kwargs):
        args={"principal":self.principal,"now":NOW,"sign_ref":"sign-1","jurisdiction_ref":"jurisdiction-1",
              "road_authority_ref":"authority-1","sign_type":"warning-sign","location":self.location,
              "observation":self.observation}
        args.update(kwargs)
        return self.engine.assess(**args)
    def test_damage_escalates_to_prompt_review(self):
        out=self.assess(); self.assertEqual(out["review_urgency"],"prompt_review")
        self.assertTrue(out["human_confirmation_required"])
    def test_good_condition_preserves_routine(self):
        self.assertEqual(self.assess(observation={**self.observation,"condition":"good"})["review_urgency"],"routine")
    def test_missing_sign_is_not_routine(self):
        self.assertEqual(self.assess(observation={**self.observation,"condition":"missing"})["review_urgency"],"prompt_review")
    def test_low_confidence_damage_requires_review(self):
        self.assertEqual(self.assess(observation={**self.observation,"confidence":0.2})["review_urgency"],"prompt_review")
    def test_no_compliance_or_traffic_control_claim(self):
        out=self.assess(); self.assertFalse(out["statutory_compliance_determined"])
        self.assertEqual(out["traffic_control_action"],"none")
    def test_rejects_bad_coordinates(self):
        with self.assertRaises(RoadSignError): self.assess(location={**self.location,"latitude":120})
    def test_rejects_timezone_naive_timestamp(self):
        with self.assertRaises(RoadSignError):
            self.assess(observation={**self.observation,"observed_at_utc":"2026-12-23T10:00:00"})
    def test_rejects_unknown_condition(self):
        with self.assertRaises(RoadSignError):
            self.assess(observation={**self.observation,"condition":"legally_noncompliant"})
    def test_permission_denied(self):
        denied=AuthenticatedPrincipal(ACCOUNT,TENANT,
            ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),
            ("tenant:operator",),(),NOW,True)
        with self.assertRaises(PolicyDenied): self.assess(principal=denied)
    def test_rejects_cross_tenant_context(self):
        other=str(uuid.uuid4())
        principal=AuthenticatedPrincipal(ACCOUNT,other,
            ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),
            ("tenant:operator",),("road.signs.assess",),NOW,True)
        with self.assertRaises(RoadSignError): self.assess(principal=principal)

if __name__=="__main__": unittest.main()
