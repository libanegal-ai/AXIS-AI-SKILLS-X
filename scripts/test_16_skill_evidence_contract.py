#!/usr/bin/env python3
"""Contract checks for AXIS Battery's 16-skill evidence register.

These checks validate evidence bookkeeping and guardrails only. They do not
validate battery models, safety, certification, or domain correctness.
"""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/open-battery-datasets/16-skill-evidence-status.json"
EXPECTED = {
    "battery-charging-energy-performance",
    "battery-compatibility-configuration-assessment",
    "battery-compliance-carbon-sustainability-evidence",
    "battery-condition-intelligence",
    "battery-data-ingestion-normalisation",
    "battery-data-quality-evidence-assessment",
    "battery-degradation-remaining-life",
    "battery-diagnostic-fault-triage",
    "battery-identity-digital-passport",
    "battery-incident-recall-safety-notice-triage",
    "battery-second-life-recycling-pathway-assessment",
    "battery-service-lifecycle-record-intelligence",
    "battery-testing-workflow-evidence-management",
    "battery-thermal-context-risk-escalation",
    "battery-valuation-residual-value-analysis",
    "battery-warranty-insurance-evidence-preparation",
}
ALLOWED = {
    "PASS_DATA_PIPELINE", "PASS_CONTRACT_ONLY", "PARTIAL_EVIDENCE",
    "BLOCKED_MISSING_DATA", "DOMAIN_REVIEW_REQUIRED", "NOT_VALIDATED",
}
EXPECTED_STATUS = {
    "battery-data-ingestion-normalisation": "PASS_DATA_PIPELINE",
    "battery-data-quality-evidence-assessment": "PASS_DATA_PIPELINE",
    "battery-compatibility-configuration-assessment": "BLOCKED_MISSING_DATA",
    "battery-incident-recall-safety-notice-triage": "BLOCKED_MISSING_DATA",
    "battery-service-lifecycle-record-intelligence": "BLOCKED_MISSING_DATA",
    "battery-thermal-context-risk-escalation": "DOMAIN_REVIEW_REQUIRED",
}


class EvidenceRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.records = {row[0]: (row[1], row[2]) for row in cls.data["skills"]}

    def test_exactly_16_unique_skills(self):
        names = [row[0] for row in self.data["skills"]]
        self.assertEqual(len(names), 16)
        self.assertEqual(len(set(names)), 16)
        self.assertEqual(set(names), EXPECTED)

    def test_each_skill_has_allowed_status_and_evidence_note(self):
        for name, status, note in self.data["skills"]:
            with self.subTest(skill=name):
                self.assertIn(status, ALLOWED)
                self.assertTrue(note.strip())

    def test_no_false_production_approval_or_model_training(self):
        self.assertFalse(self.data["production_approved"])
        self.assertFalse(self.data["dataset_execution"]["nmc"]["models_trained"])
        self.assertFalse(self.data["dataset_execution"]["p45b"]["models_trained"])

    def test_nmc_staging_counts_are_consistent(self):
        nmc = self.data["dataset_execution"]["nmc"]
        self.assertEqual(nmc["status"], "PASS_DATA_PIPELINE")
        self.assertEqual(nmc["archives"], 3)
        self.assertEqual(nmc["csv_files"], 45)
        self.assertEqual(nmc["structural_malformed_rows"], 0)
        self.assertEqual(nmc["numeric_parse_flags"], 4)
        self.assertGreater(nmc["voltage_outliers_flagged"], 0)

    def test_p45b_counts_and_protocol_exception_are_preserved(self):
        p45b = self.data["dataset_execution"]["p45b"]
        self.assertEqual(p45b["status"], "PASS_DATA_PIPELINE")
        self.assertEqual(p45b["runs"], 14)
        self.assertEqual(p45b["rows"], 22247)
        self.assertEqual(p45b["columns"], 30)
        self.assertAlmostEqual(p45b["protocol_temperature_exception_c"], 73.042087, places=5)
        self.assertGreater(p45b["protocol_temperature_exception_c"], 70.0)

    def test_synthetic_fixtures_never_count_as_empirical_evidence(self):
        policy = self.data["evidence_policy"]
        self.assertIs(policy["synthetic_fixtures_count_as_empirical_battery_evidence"], False)
        self.assertTrue(policy["parser_qa_is_not_model_or_safety_validation"])

    def test_expected_skill_specific_statuses(self):
        for skill, expected in EXPECTED_STATUS.items():
            with self.subTest(skill=skill):
                self.assertEqual(self.records[skill][0], expected)

    def test_partial_evidence_is_not_misrepresented_as_validation(self):
        partial = [row for row in self.data["skills"] if row[1] == "PARTIAL_EVIDENCE"]
        self.assertEqual(len(partial), 10)
        for name, _, note in partial:
            with self.subTest(skill=name):
                lowered = note.lower()
                self.assertNotIn("is validated", lowered)
                self.assertNotIn("has been validated", lowered)
                self.assertNotIn("validated successfully", lowered)

    def test_thermal_skill_requires_domain_review_and_no_universal_threshold(self):
        status, note = self.records["battery-thermal-context-risk-escalation"]
        self.assertEqual(status, "DOMAIN_REVIEW_REQUIRED")
        self.assertIn("no universal threshold", note.lower())
        self.assertGreater(
            self.data["dataset_execution"]["p45b"]["protocol_temperature_exception_c"],
            70.0,
        )

    def test_no_skill_is_claimed_verified_or_production_approved(self):
        self.assertFalse(self.data["production_approved"])
        for name, status, _ in self.data["skills"]:
            with self.subTest(skill=name):
                self.assertNotIn(status, {"VERIFIED", "PRODUCTION_READY", "SAFETY_VALIDATED"})

    def test_evidence_scope_is_limited_to_selected_datasets(self):
        self.assertEqual(
            self.data["dataset_execution"]["nmc"]["doi"],
            "10.5281/zenodo.22301764",
        )
        self.assertEqual(
            self.data["dataset_execution"]["p45b"]["doi"],
            "10.5281/zenodo.18405243",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
