import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from twin import TwinValidationError,validate_snapshot,compare_snapshots
class DigitalTwinCoreTests(unittest.TestCase):
 def record(self,asset="a",target="b"):
  return {"tenant_ref":"t1","asset_ref":asset,"site_ref":"site","source_ref":"inventory","observed_at":"2026-12-24T10:00:00Z","evidence_refs":["ev://1"],"attributes":{"kind":"pump","state":"in_service"},"relationships":[{"target_ref":target,"relationship_type":"feeds","evidence_ref":"ev://1"}]}
 def test_validates_and_deterministically_hashes_graph(self):
  a=validate_snapshot([self.record("a"),self.record("b","a")],tenant_ref="t1");b=validate_snapshot([self.record("b","a"),self.record("a")],tenant_ref="t1")
  self.assertEqual(a["snapshot_sha256"],b["snapshot_sha256"]);self.assertEqual(a["asset_count"],2);self.assertTrue(a["human_review_required"]);self.assertFalse(a["automated_action_issued"])
 def test_rejects_cross_tenant(self):
  with self.assertRaisesRegex(TwinValidationError,"tenant scope mismatch"):validate_snapshot([self.record()],tenant_ref="t2")
 def test_rejects_duplicate_assets(self):
  with self.assertRaisesRegex(TwinValidationError,"duplicate asset_ref"):validate_snapshot([self.record("a"),self.record("a","b")],tenant_ref="t1")
 def test_rejects_dangling_relationship(self):
  with self.assertRaisesRegex(TwinValidationError,"outside supplied snapshot"):validate_snapshot([self.record()],tenant_ref="t1")
 def test_rejects_unreferenced_edge_evidence(self):
  x=self.record();x["relationships"][0]["evidence_ref"]="ev://missing"
  with self.assertRaisesRegex(TwinValidationError,"relationship evidence"):validate_snapshot([x,self.record("b","a")],tenant_ref="t1")
 def test_rejects_timezone_naive_timestamp(self):
  x=self.record();x["observed_at"]="2026-12-24T10:00:00"
  with self.assertRaisesRegex(TwinValidationError,"timezone"):validate_snapshot([x,self.record("b","a")],tenant_ref="t1")
 def test_rejects_sensitive_or_control_fields(self):
  x=self.record();x["password"]="secret"
  with self.assertRaisesRegex(TwinValidationError,"unsupported or sensitive"):validate_snapshot([x,self.record("b","a")],tenant_ref="t1")
 def test_compares_snapshots_without_actuation(self):
  old=validate_snapshot([self.record("a"),self.record("b","a")],tenant_ref="t1");newrec=self.record("a");newrec["attributes"]["state"]="maintenance";new=validate_snapshot([newrec,self.record("b","a")],tenant_ref="t1");delta=compare_snapshots(old,new)
  self.assertEqual(delta["changed_asset_refs"],["a"]);self.assertTrue(delta["human_review_required"]);self.assertFalse(delta["automated_action_issued"])
if __name__=="__main__":unittest.main()
