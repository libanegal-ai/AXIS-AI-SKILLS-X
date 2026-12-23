import unittest

from src.explainability import explain_assessment


def sample():
    return {
        "request_id": "fnd010-test",
        "assessment_id": "demo-assessment",
        "statements": [
            {"statement_id":"S1","text":"The supplied record reports battery capacity of 64 kWh.","class":"INFORMATIONAL","evidence_ids":["E1"],"assumptions":[],"uncertainty_notes":[]},
            {"statement_id":"S2","text":"Capacity may decline over the next period.","class":"PREDICTIVE","evidence_ids":["E2"],"assumptions":["Historical trend continues"],"uncertainty_notes":["Forecast is not validated for this asset."]},
            {"statement_id":"S3","text":"Request a qualified inspection before operational reliance.","class":"RECOMMENDATION","evidence_ids":["E1","E2"],"assumptions":[],"uncertainty_notes":[]}
        ],
        "evidence":[
            {"evidence_id":"E1","source_label":"Synthetic inspection record","status":"available"},
            {"evidence_id":"E2","source_label":"Synthetic trend output","status":"unverified"}
        ],
        "rationale":[
            {"rationale_id":"R1","text":"The reported record supports the informational statement.","supports_statement_ids":["S1"],"evidence_ids":["E1"]}
        ],
        "conflict_groups":[]
    }


class FND010Tests(unittest.TestCase):
    def test_builds_explanation(self):
        result = explain_assessment(sample())
        self.assertIn("traceable explanation", result["explanation"]["summary"])

    def test_preserves_epistemic_classes(self):
        result = explain_assessment(sample())
        classes = [item["class"] for item in result["statement_trace"]]
        self.assertEqual(classes, ["INFORMATIONAL", "PREDICTIVE", "RECOMMENDATION"])

    def test_separates_prediction_and_recommendation(self):
        result = explain_assessment(sample())
        self.assertEqual(len(result["explanation"]["estimates_predictions"]), 1)
        self.assertEqual(len(result["explanation"]["recommendations"]), 1)

    def test_unknown_evidence_reference_flags_error(self):
        p = sample()
        p["statements"][0]["evidence_ids"] = ["UNKNOWN"]
        result = explain_assessment(p)
        self.assertIn("EVIDENCE_REFERENCE_NOT_FOUND", [f["code"] for f in result["findings"]])
        self.assertTrue(result["human_review_required"])

    def test_statement_without_evidence_requires_review(self):
        p = sample()
        p["statements"][0]["evidence_ids"] = []
        result = explain_assessment(p)
        self.assertIn("STATEMENT_WITHOUT_EVIDENCE", [f["code"] for f in result["findings"]])

    def test_stale_or_unverified_evidence_is_visible(self):
        result = explain_assessment(sample())
        self.assertTrue(any("unverified" in note for note in result["explanation"]["uncertainty"]))

    def test_declared_conflict_requires_human_review(self):
        p = sample()
        p["conflict_groups"] = [{"conflict_id":"C1","statement_ids":["S1","S2"]}]
        result = explain_assessment(p)
        self.assertIn("DECLARED_STATEMENT_CONFLICT", [f["code"] for f in result["findings"]])
        self.assertTrue(result["human_review_required"])

    def test_rationale_unknown_statement_rejected(self):
        p = sample()
        p["rationale"][0]["supports_statement_ids"] = ["MISSING"]
        with self.assertRaises(ValueError):
            explain_assessment(p)

    def test_duplicate_ids_rejected(self):
        p = sample()
        p["statements"].append(dict(p["statements"][0]))
        with self.assertRaises(ValueError):
            explain_assessment(p)

    def test_rationale_evidence_must_link_to_statement(self):
        p = sample()
        p["rationale"][0]["evidence_ids"] = ["E2"]
        result = explain_assessment(p)
        self.assertIn("RATIONALE_EVIDENCE_NOT_LINKED", [f["code"] for f in result["findings"]])

    def test_deterministic_output(self):
        p = sample()
        self.assertEqual(explain_assessment(p), explain_assessment(p))

    def test_does_not_claim_decision_authority(self):
        result = explain_assessment(sample())
        self.assertEqual(result["decision_authority"], "qualified_human_or_authorised_host_process")

    def test_human_review_can_be_requested(self):
        p = sample()
        p["human_review_requested"] = True
        result = explain_assessment(p)
        self.assertTrue(result["human_review_required"])


if __name__ == "__main__":
    unittest.main()
