import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import assess
class DefensiveCyberSkillTests(unittest.TestCase):
 def setUp(self): self.record={"tenant_ref":"tenant-test","subject_ref":"asset-pseudo-01","source_ref":"authorised-cyber-assessment","observed_at":"2026-12-24T10:00:00Z","evidence_refs":["evidence://synthetic/001"],"observations":[{"observation_code":"FINDING-001","severity":4,"evidence_ref":"evidence://synthetic/001"}]}
 def test_returns_informational_human_review(self):
  r=assess(self.record,tenant_ref="tenant-test");self.assertEqual(r["priority_band"],"HIGH");self.assertTrue(r["human_review_required"]);self.assertFalse(r["automated_action_issued"]);self.assertEqual(len(r["record_sha256"]),64)
 def test_rejects_cross_tenant(self):
  with self.assertRaisesRegex(ValueError,"tenant scope mismatch"):assess(self.record,tenant_ref="other")
 def test_rejects_credentials_and_offensive_fields(self):
  for k in ("password","private_key","exploit_payload","remote_shell","credential_dump"):
   x=dict(self.record);x[k]="prohibited"
   with self.subTest(field=k),self.assertRaisesRegex(ValueError,"prohibited"):assess(x,tenant_ref="tenant-test")
 def test_rejects_bad_evidence_or_severity(self):
  x=dict(self.record);x["observations"]=[{"observation_code":"F","severity":6,"evidence_ref":"evidence://synthetic/001"}]
  with self.assertRaisesRegex(ValueError,"severity"):assess(x,tenant_ref="tenant-test")
  x["observations"]=[{"observation_code":"F","severity":2,"evidence_ref":"evidence://other"}]
  with self.assertRaisesRegex(ValueError,"supplied evidence"):assess(x,tenant_ref="tenant-test")
if __name__=="__main__":unittest.main()
