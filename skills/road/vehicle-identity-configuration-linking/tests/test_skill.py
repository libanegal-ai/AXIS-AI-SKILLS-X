import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from skill import run

class SkillTests(unittest.TestCase):
    def payload(self):
        return {"request_id":"SYN-REQ-001","identifiers":[{"type":"operator_asset_ref","value":"SYN-V001","source_ref":"SYN-SRC-A"},{"type":"vin_token","value":"SYN-VIN-TOKEN","source_ref":"SYN-SRC-B"}],"records":[{"record_ref":"SYN-REC-1","identifier_type":"operator_asset_ref","identifier_value":"SYN-V001","configuration_ref":"SYN-CONFIG-A","source_ref":"SYN-SRC-A"},{"record_ref":"SYN-REC-2","identifier_type":"vin_token","identifier_value":"SYN-VIN-TOKEN","configuration_ref":"SYN-CONFIG-A","source_ref":"SYN-SRC-B"}]}
    def test_valid_synthetic_input(self):
        out=run(self.payload())
        self.assertTrue(out["human_review_required"])
        self.assertEqual(out["skill_version"],"0.1.0")
    def test_output_never_claims_certification(self):
        out=run(self.payload())
        self.assertFalse(out["identity_verified"])
    def test_bad_shape_rejected(self):
        with self.assertRaises(ValueError): run({"unexpected":True})
    def test_empty_request_rejected(self):
        p=self.payload(); p["request_id"]=" "
        with self.assertRaises(ValueError): run(p)

if __name__=="__main__": unittest.main()
