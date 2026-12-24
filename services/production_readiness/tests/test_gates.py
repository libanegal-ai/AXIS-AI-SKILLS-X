import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from gates import evaluate_release,REQUIRED_GATES,ProductionGateError
SHA="a"*40
def evidence():
 return {g:{"evidence_ref":"https://evidence.example/"+g,"sha256":"b"*64,"release_sha":SHA,"gate_id":g,"issued_at":"2026-12-24T00:00:00Z","issuer":"independent-evidence-service","status":"passed","reviewer_independent":True} for g in REQUIRED_GATES}
class GateTests(unittest.TestCase):
 def test_missing_evidence_blocks_release(self):
  r=evaluate_release(release_sha=SHA,evidence={},evidence_verifier=lambda *a:True)
  self.assertFalse(r["production_approved"]);self.assertEqual(r["passed_gates"],0)
 def test_all_verified_evidence_passes_gate_model(self):
  r=evaluate_release(release_sha=SHA,evidence=evidence(),evidence_verifier=lambda *a:True)
  self.assertTrue(r["production_approved"]);self.assertEqual(r["passed_gates"],len(REQUIRED_GATES))
 def test_verifier_failure_blocks_gate(self):
  e=evidence();r=evaluate_release(release_sha=SHA,evidence=e,evidence_verifier=lambda gate,item:gate!="kms_hsm_signing")
  self.assertFalse(r["production_approved"])
 def test_evidence_must_bind_exact_release_commit(self):
  e=evidence();e["exact_commit_ci"]["release_sha"]="c"*40
  r=evaluate_release(release_sha=SHA,evidence=e,evidence_verifier=lambda *a:True)
  self.assertFalse(r["production_approved"])
 def test_security_review_requires_independent_reviewer(self):
  e=evidence();e["independent_security_review"]["reviewer_independent"]=False
  r=evaluate_release(release_sha=SHA,evidence=e,evidence_verifier=lambda *a:True)
  self.assertFalse(r["production_approved"])
 def test_evidence_cannot_be_reused_for_another_gate(self):
  e=evidence();e["kms_hsm_signing"]["gate_id"]="oidc_provider"
  r=evaluate_release(release_sha=SHA,evidence=e,evidence_verifier=lambda *a:True)
  self.assertFalse(r["production_approved"])
 def test_missing_evidence_provenance_blocks_gate(self):
  e=evidence();del e["backup_restore_dr"]["issuer"]
  r=evaluate_release(release_sha=SHA,evidence=e,evidence_verifier=lambda *a:True)
  self.assertFalse(r["production_approved"])
 def test_invalid_release_sha_rejected(self):
  with self.assertRaises(ProductionGateError):evaluate_release(release_sha="main",evidence={},evidence_verifier=lambda *a:True)
if __name__=="__main__":unittest.main()
