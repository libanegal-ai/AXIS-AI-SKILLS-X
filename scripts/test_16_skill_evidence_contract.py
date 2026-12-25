#!/usr/bin/env python3
"""Contract checks for AXIS Battery's 16-skill evidence register.

These checks validate evidence bookkeeping and guardrails. They do not validate
battery models, safety, certification, or the domain correctness of skill outputs.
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


class EvidenceRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_exactly_16_unique_skills(self):
        names = [row[0] for row in self.data["skills"]]
        self.assertEqual(len(names), 16)
        self.assertEqual(len(set(names)), 16)
        self.assertEqual(set(names), EXPECTED)

    def test_each_skill_has_status_and_measurement_plan(self):
        for name, status, plan in self.data["skills"]:
            with self.subTest(skill=name):
                self.assertIn(status, ALLOWED)
                self.assertTrue(plan.strip())

    def test_no_false_production_approval(self):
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

    def test_p45b_staging_counts_and_exception_are_preserved(self):
        p45b = self.data["dataset_execution"]["p45b"]
        self.assertEqual(p45b["status"], "PASS_DATA_PIPELINE")
        self.assertEqual(p45b["runs"], 14)
        self.assertEqual(p45b["rows"], 22247)
        self.assertEqual(p45b["columns"], 30)
        self.assertGreater(p45b["protocol_temperature_exception_c"], 70)

    def test_synthetic_data_never_counts_as_empirical_evidence(self):
        policy = self.data["evidence_policy"]
        self.assertTrue(policy["synthetic_fixtures_count_as_empirical_battery_evidence"] is False)
        self.assertTrue(policy["parser_qa_is_not_model_or_safety_validation"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
