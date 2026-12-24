import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import assess
class InfrastructureTwinSkillTests(unittest.TestCase):
 def setUp(self): self.record={"tenant_ref":"tenant-test","asset_ref":"asset-001","site_ref":"site-001","source_ref":"authorised-inventory","observed_at":"2026-12-24T10:00:00Z","evidence_refs":["evidence://synthetic/001"],"attributes":{"asset_type":"pump","lifecycle_state":"in_service"},"relationships":[{"target_ref":"asset-002","relationship_type":"supplied_by","evidence_ref":"evidence://synthetic/001"}],"observations":[]}
 def test_returns_informational_review_only(self):
  r=assess(self.record,tenant_ref="tenant-test");self.assertEqual(r["result_class"],"INFORMATIONAL");self.assertTrue(r["human_review_required"]);self.assertFalse(r["automated_action_issued"]);self.assertEqual(len(r["record_sha256"]),64)
 def test_rejects_cross_tenant(self):
  with self.assertRaisesRegex(ValueError,"tenant scope mismatch"):assess(self.record,tenant_ref="other")
 def test_rejects_unreferenced_relationship_evidence(self):
  x=dict(self.record);x["relationships"]=[{"target_ref":"asset-002","relationship_type":"feeds","evidence_ref":"evidence://other"}]
  with self.assertRaisesRegex(ValueError,"relationship evidence"):assess(x,tenant_ref="tenant-test")
 def test_rejects_personal_and_control_fields(self):
  for k in ("person_name","face_image","credential_secret","actuator_command","remote_shutdown"):
   x=dict(self.record);x[k]="prohibited"
   with self.subTest(field=k),self.assertRaisesRegex(ValueError,"prohibited"):assess(x,tenant_ref="tenant-test")
