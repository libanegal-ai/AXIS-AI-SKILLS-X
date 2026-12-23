"""End-to-end adapter tests using the actual ten Foundational Skill functions."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "foundational-integration" / "src"))
sys.path.insert(0, str(ROOT / "services" / "foundational-e2e" / "src"))
for package in (
    "mobility-data-interpretation", "universal-asset-identity",
    "mobility-context-understanding", "multi-source-evidence-analysis",
    "mobility-event-reasoning", "predictive-intelligence",
    "simulation-scenario-intelligence", "human-approval-escalation",
    "cross-system-interoperability", "explainable-mobility-decision-support",
):
    sys.path.insert(0, str(ROOT / "skills" / "foundational" / package / "src"))

from pipeline import ALLOWED_SKILLS
from workflow import SKILL_ORDER, run_mobility_evidence_workflow
from interpret import interpret
from identity import structure_identities
from context import structure_context
from evidence import analyse_evidence
from events import reason_about_events
from predictive import analyse_series
from scenario import compare_scenarios
from approval import process_approvals
from interoperability import map_contract_record
from explainability import explain_assessment


SKILLS = {
    "axis.foundational.mobility-data-interpretation": interpret,
    "axis.foundational.universal-asset-identity": structure_identities,
    "axis.foundational.mobility-context-understanding": structure_context,
    "axis.foundational.multi-source-evidence-analysis": analyse_evidence,
    "axis.foundational.mobility-event-reasoning": reason_about_events,
    "axis.foundational.predictive-intelligence": analyse_series,
    "axis.foundational.simulation-scenario-intelligence": compare_scenarios,
    "axis.foundational.human-approval-escalation": process_approvals,
    "axis.foundational.cross-system-interoperability": map_contract_record,
    "axis.foundational.explainable-mobility-decision-support": explain_assessment,
}


def sample_case():
    return {
        "request_id": "E2E-DEMO-001",
        "domain": "road_electric_mobility",
        "declared_use": "planning",
        "mobility_records": [{
            "record_id": "REC-001", "observed_at": "2026-12-22T10:00:00Z",
            "source": {"source_type": "system", "source_reference": "demo://telematics/001"},
            "fields": {"odometer_km": {"value": 12500, "unit": "km"}},
        }],
        "asset_records": [{
            "axis_asset_id": "AXA-DEMO-001", "asset_type": "vehicle",
            "identifiers": [{
                "namespace": "demo-vin", "value": "DEMO123456789",
                "issuer": "demo-source", "evidence_reference": "EVID-001",
                "asserted_at": "2026-12-22T10:00:00Z",
                "declared_verification": "unverified",
            }],
            "source": {"source_type": "system", "source_reference": "demo://asset/001"},
        }],
        "context_items": [{
            "category": "asset", "key": "asset_type", "value": "vehicle",
            "source_reference": "demo://asset/001", "assertion_status": "system_reported",
        }],
        "required_context_categories": ["asset", "operational"],
        "evidence_records": [{
            "record_id": "EVID-001", "subject_id": "AXA-DEMO-001",
            "claim_key": "asset_identity", "value": "DEMO123456789",
            "source_reference": "demo://asset/001", "source_type": "system",
            "assertion_status": "system_reported",
        }],
        "events": [{
            "event_id": "EVT-001", "entity_id": "AXA-DEMO-001",
            "event_type": "inspection_recorded", "occurred_at": "2026-12-22T10:00:00Z",
            "recorded_at": "2026-12-22T10:05:00Z",
            "source_reference": "demo://inspection/001",
            "assertion_status": "system_reported",
        }],
        "prediction": {
            "entity_id": "AXA-DEMO-001", "metric": "odometer_km", "unit": "km",
            "forecast_steps": 1,
            "observations": [
                {"observation_id": "OBS-1", "timestamp": "2026-12-20T10:00:00Z", "value": 12400, "source_reference": "demo://odo/1"},
                {"observation_id": "OBS-2", "timestamp": "2026-12-21T10:00:00Z", "value": 12450, "source_reference": "demo://odo/2"},
                {"observation_id": "OBS-3", "timestamp": "2026-12-22T10:00:00Z", "value": 12500, "source_reference": "demo://odo/3"},
            ],
        },
        "scenario": {
            "metric": "illustrative_energy_use", "unit": "kWh",
            "baseline_value": 100,
            "scenarios": [{
                "scenario_id": "SC-BASE", "label": "Illustrative baseline",
                "multiplier": 1.0, "additive_delta": 0.0,
                "assumptions": ["Illustrative arithmetic only."],
            }],
        },
        "approval_requests": [{
            "approval_id": "APR-001", "action": "review_assessment",
            "requester_id": "requester-demo", "required_role": "qualified_reviewer",
            "decision": "pending", "reason": "Human review is required.",
            "evidence_references": ["EVID-001"],
        }],
        "interoperability": {
            "source_contract": {
                "system_id": "demo-source", "contract_id": "asset-v1",
                "version": "1.0", "supported_versions": ["1.0"],
                "fields": [{"name": "asset_ref", "type": "string", "required": True}],
            },
            "target_contract": {
                "system_id": "axis-demo", "contract_id": "axis-asset-v1",
                "version": "1.0", "supported_versions": ["1.0"],
                "fields": [{"name": "asset_id", "type": "string", "required": True}],
            },
            "field_map": [{"source_field": "asset_ref", "target_field": "asset_id"}],
            "record": {"asset_ref": "AXA-DEMO-001"},
        },
    }


class FoundationalE2ETests(unittest.TestCase):
    def test_all_ten_real_skill_functions_execute_in_order(self):
        result = run_mobility_evidence_workflow(sample_case(), SKILLS)
        self.assertEqual(result["completed_skill_count"], 10)
        self.assertEqual(result["expected_skill_count"], 10)
        self.assertEqual([s["skill_id"] for s in result["steps"]], SKILL_ORDER)
        self.assertTrue(all(s["status"] == "completed" for s in result["steps"]))

    def test_pipeline_requires_human_review(self):
        result = run_mobility_evidence_workflow(sample_case(), SKILLS)
        self.assertEqual(result["status"], "completed_with_human_review")
        self.assertTrue(result["human_review_required"])

    def test_explainability_uses_prior_skill_execution_traces(self):
        result = run_mobility_evidence_workflow(sample_case(), SKILLS)
        final = result["steps"][-1]["output"]["skill_result"]
        self.assertEqual(len(final["statement_trace"]), 9)
        self.assertTrue(all("not independent verification" in s["text"] for s in final["statement_trace"]))

    def test_all_skill_ids_are_registered(self):
        self.assertEqual(set(SKILL_ORDER), ALLOWED_SKILLS)
        self.assertEqual(len(set(SKILL_ORDER)), 10)

    def test_missing_skill_handler_is_rejected_before_execution(self):
        incomplete = dict(SKILLS)
        incomplete.pop(SKILL_ORDER[3])
        with self.assertRaises(ValueError):
            run_mobility_evidence_workflow(sample_case(), incomplete)

    def test_approval_cannot_be_accepted_without_host_authorizer(self):
        case = sample_case()
        case["approval_requests"][0]["decision"] = "approve"
        case["approval_requests"][0]["approver_id"] = "reviewer-demo"
        case["approval_requests"][0]["approver_role"] = "qualified_reviewer"
        result = run_mobility_evidence_workflow(case, SKILLS)
        approval_step = result["steps"][7]
        self.assertEqual(approval_step["status"], "failed")
        self.assertEqual(approval_step["error_type"], "PermissionError")
        self.assertEqual(result["status"], "needs_review")

    def test_host_authorizer_is_called_for_approval(self):
        case = sample_case()
        case["approval_requests"][0].update({
            "decision": "approve", "approver_id": "reviewer-demo",
            "approver_role": "qualified_reviewer",
        })
        seen = []
        result = run_mobility_evidence_workflow(
            case, SKILLS, approval_authorizer=lambda item: seen.append(item["approval_id"]) or True
        )
        self.assertEqual(seen, ["APR-001"])
        self.assertEqual(result["completed_skill_count"], 10)

    def test_evidence_provenance_is_not_promoted_to_verified(self):
        result = run_mobility_evidence_workflow(sample_case(), SKILLS)
        final = result["steps"][-1]["output"]["skill_result"]
        self.assertEqual(final["statement_trace"][0]["evidence_statuses"], ["unverified"])

    def test_domain_and_case_sections_are_validated(self):
        case = sample_case()
        case["domain"] = "unknown_domain"
        with self.assertRaises(ValueError):
            run_mobility_evidence_workflow(case, SKILLS)

    def test_handler_identity_mismatch_is_rejected(self):
        broken = dict(SKILLS)
        broken[SKILL_ORDER[0]] = lambda payload: {"skill_id": "unregistered.skill"}
        result = run_mobility_evidence_workflow(sample_case(), broken)
        first_step = result["steps"][0]
        self.assertEqual(first_step["status"], "failed")
        self.assertEqual(first_step["error_type"], "ValueError")
        self.assertEqual(result["status"], "needs_review")


if __name__ == "__main__":
    unittest.main()
