import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.triage import assess_observation

def sample():
    return {
        "sign_ref":"SYN-SIGN-001","jurisdiction_ref":"SYN-JUR-01",
        "road_authority_ref":"SYN-AUTH-01","sign_type":"warning",
        "location":{"latitude":9.5,"longitude":44.0,"location_source_ref":"synthetic-location-01"},
        "observation":{"condition":"good","urgency":"routine","observed_at_utc":"2026-12-24T10:00:00Z",
            "source_ref":"synthetic-observation-01","reporter_ref":"synthetic-reporter-01",
            "confidence":0.8,"notes":"Synthetic test record"}
    }

class RoadSignSkillTests(unittest.TestCase):
    def test_valid_observation_is_structured(self):
        out=assess_observation(sample())
        self.assertEqual(out["condition"],"good")
        self.assertEqual(out["review_urgency"],"routine")
    def test_damage_escalates_from_routine(self):
        p=sample(); p["observation"]["condition"]="damaged"
        self.assertEqual(assess_observation(p)["review_urgency"],"prompt_review")
    def test_missing_sign_escalates(self):
        p=sample(); p["observation"]["condition"]="missing"
        self.assertEqual(assess_observation(p)["review_urgency"],"prompt_review")
    def test_obstruction_escalates(self):
        p=sample(); p["observation"]["condition"]="obstructed"
        self.assertEqual(assess_observation(p)["review_urgency"],"prompt_review")
    def test_low_confidence_damage_is_reviewed(self):
        p=sample(); p["observation"].update(condition="damaged",confidence=0.2,urgency="urgent_review")
        self.assertEqual(assess_observation(p)["review_urgency"],"prompt_review")
    def test_bad_latitude_rejected(self):
        p=sample(); p["location"]["latitude"]=91
        with self.assertRaisesRegex(ValueError,"latitude_invalid"): assess_observation(p)
    def test_boolean_confidence_rejected(self):
        p=sample(); p["observation"]["confidence"]=True
        with self.assertRaisesRegex(ValueError,"confidence_invalid"): assess_observation(p)
    def test_timezone_required(self):
        p=sample(); p["observation"]["observed_at_utc"]="2026-12-24T10:00:00"
        with self.assertRaisesRegex(ValueError,"timezone_required"): assess_observation(p)
    def test_unknown_fields_rejected(self):
        p=sample(); p["extra"]="no"
        with self.assertRaisesRegex(ValueError,"input_fields_mismatch"): assess_observation(p)
    def test_digest_is_deterministic(self):
        p=sample()
        self.assertEqual(assess_observation(p)["input_sha256"],assess_observation(copy.deepcopy(p))["input_sha256"])
    def test_output_never_claims_compliance(self):
        out=assess_observation(sample())
        self.assertFalse(out["statutory_compliance_determined"])
        self.assertTrue(out["human_confirmation_required"])
        self.assertEqual(out["traffic_control_action"],"none")

if __name__ == "__main__":
    unittest.main()
