import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import structure_request
BASE={"request_ref":"req-01","jurisdiction_ref":"j-01","source_ref":"synthetic","request_type":"breakdown","status":"submitted","reported_at":"2026-12-24T12:00:00Z","caller_reported_urgency":"routine"}
class AssistanceTests(unittest.TestCase):
 def test_valid_intake(self):
  out=structure_request(BASE,tenant_ref="t")
  self.assertFalse(out["dispatch_performed"])
  self.assertFalse(out["urgency_independently_assessed"])
 def test_missing_required(self):
  with self.assertRaises(ValueError): structure_request({k:v for k,v in BASE.items() if k!="source_ref"},tenant_ref="t")
 def test_invalid_type(self):
  with self.assertRaises(ValueError): structure_request({**BASE,"request_type":"police_dispatch"},tenant_ref="t")
 def test_invalid_status(self):
  with self.assertRaises(ValueError): structure_request({**BASE,"status":"dispatched"},tenant_ref="t")
 def test_timezone_required(self):
  with self.assertRaises(ValueError): structure_request({**BASE,"reported_at":"2026-12-24T12:00:00"},tenant_ref="t")
 def test_personal_phone_rejected(self):
  with self.assertRaises(ValueError): structure_request({**BASE,"phone_number":"+000000"},tenant_ref="t")
 def test_precise_location_rejected(self):
  with self.assertRaises(ValueError): structure_request({**BASE,"precise_location":"coordinates"},tenant_ref="t")
 def test_invalid_urgency(self):
  with self.assertRaises(ValueError): structure_request({**BASE,"caller_reported_urgency":"critical"},tenant_ref="t")
 def test_tenant_required(self):
  with self.assertRaises(ValueError): structure_request(BASE,tenant_ref="")
 def test_purpose_allowlist(self):
  with self.assertRaises(ValueError): structure_request(BASE,tenant_ref="t",purpose="dispatch")
 def test_digest_deterministic(self):
  self.assertEqual(structure_request(BASE,tenant_ref="t")["source_record_sha256"],structure_request(BASE,tenant_ref="t")["source_record_sha256"])
if __name__=="__main__": unittest.main()
