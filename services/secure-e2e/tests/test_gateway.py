"""Secure gateway integration tests using actual Foundational Skill functions."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "secure-runtime" / "src"))
sys.path.insert(0, str(ROOT / "services" / "foundational-integration" / "src"))
sys.path.insert(0, str(ROOT / "services" / "foundational-e2e" / "src"))
sys.path.insert(0, str(ROOT / "services" / "foundational-e2e" / "tests"))
sys.path.insert(0, str(ROOT / "services" / "secure-e2e" / "src"))
for package in (
    "mobility-data-interpretation", "universal-asset-identity",
    "mobility-context-understanding", "multi-source-evidence-analysis",
    "mobility-event-reasoning", "predictive-intelligence",
    "simulation-scenario-intelligence", "human-approval-escalation",
    "cross-system-interoperability", "explainable-mobility-decision-support",
):
    sys.path.insert(0, str(ROOT / "skills" / "foundational" / package / "src"))

from security import ExecutionContext, HashChainAudit, SecureSkillRuntime, SkillDescriptor, PolicyDenied
from gateway import run_secure_mobility_workflow
from test_workflow import SKILLS, sample_case
from workflow import SKILL_ORDER


class SecureGatewayTests(unittest.TestCase):
    def setUp(self):
        self.case = sample_case()
        self.context = ExecutionContext(
            tenant_id="tenant-alpha", actor_id="actor-alpha",
            request_id=self.case["request_id"], correlation_id="corr-alpha",
            granted_scopes=("mobility:read", "mobility:assess"),
            granted_data_classes=("internal",),
            environment="test",
        )
        self.audit = HashChainAudit()
        self.approval_events = []
        self.runtime = SecureSkillRuntime(
            environment="test",
            schema_validator=lambda schema, value: isinstance(value, dict),
            audit_sink=lambda event: self.audit.append(event),
        )
        self.descriptors = {
            skill_id: SkillDescriptor(
                skill_id=skill_id, version="0.1.0", lifecycle_status="draft",
                commercial_use_allowed=False, required_scopes=("mobility:read",),
                data_classes=("internal",), risk_classification="low",
                human_approval_required=False, network_access=False,
            )
            for skill_id in SKILL_ORDER
        }
        self.schemas = {
            skill_id: {"input": {"type": "object"}, "output": {"type": "object"}}
            for skill_id in SKILL_ORDER
        }

    def run_gateway(self, **overrides):
        args = {
            "case": self.case, "skill_functions": SKILLS,
            "descriptors": self.descriptors, "schemas": self.schemas,
            "runtime": self.runtime, "context": self.context,
            "approval_audit_sink": lambda event: self.approval_events.append(dict(event)) or True,
        }
        args.update(overrides)
        return run_secure_mobility_workflow(**args)

    def test_all_ten_skills_run_through_secure_runtime(self):
        result = self.run_gateway()
        self.assertEqual(result["completed_skill_count"], 10)
        self.assertEqual(result["status"], "completed_with_human_review")
        events = self.audit.events
        self.assertEqual(sum(e["event_type"] == "skill_invocation_started" for e in events), 10)
        self.assertEqual(sum(e["event_type"] == "skill_invocation_completed" for e in events), 10)
        self.assertTrue(all(e["tenant_id"] == "tenant-alpha" for e in events))
        self.assertTrue(self.audit.verify())

    def test_missing_scope_fails_closed_before_any_skill_executes(self):
        context = ExecutionContext(**{**self.context.__dict__, "granted_scopes": ()})
        result = self.run_gateway(context=context)
        self.assertEqual(result["status"], "needs_review")
        self.assertEqual(result["completed_skill_count"], 0)
        self.assertEqual(result["steps"][0]["error_type"], "PolicyDenied")
        self.assertEqual(len(self.audit.events), 0)

    def test_request_context_must_match_case(self):
        context = ExecutionContext(**{**self.context.__dict__, "request_id": "OTHER-REQUEST"})
        with self.assertRaises(PolicyDenied):
            self.run_gateway(context=context)

    def test_tenant_context_is_attributed_per_workflow(self):
        self.run_gateway()
        second_case = sample_case()
        second_case["request_id"] = "E2E-DEMO-002"
        second_context = ExecutionContext(
            tenant_id="tenant-beta", actor_id="actor-beta",
            request_id=second_case["request_id"], correlation_id="corr-beta",
            granted_scopes=("mobility:read",), granted_data_classes=("internal",),
            environment="test",
        )
        run_secure_mobility_workflow(
            case=second_case, skill_functions=SKILLS, descriptors=self.descriptors,
            schemas=self.schemas, runtime=self.runtime, context=second_context,
            approval_audit_sink=lambda event: True,
        )
        tenants = {event["tenant_id"] for event in self.audit.events}
        self.assertEqual(tenants, {"tenant-alpha", "tenant-beta"})
        self.assertTrue(self.audit.verify())

    def test_descriptor_set_must_be_exact(self):
        incomplete = dict(self.descriptors)
        incomplete.pop(SKILL_ORDER[-1])
        with self.assertRaises(PolicyDenied):
            self.run_gateway(descriptors=incomplete)

    def test_descriptor_identity_mismatch_is_denied(self):
        broken = dict(self.descriptors)
        original = broken[SKILL_ORDER[0]]
        broken[SKILL_ORDER[0]] = SkillDescriptor(**{
            **original.__dict__, "skill_id": "axis.foundational.unregistered",
        })
        with self.assertRaises(PolicyDenied):
            self.run_gateway(descriptors=broken)

    def test_schema_rejection_blocks_skill_execution(self):
        schemas = dict(self.schemas)
        schemas[SKILL_ORDER[0]] = {"input": {"type": "object"}, "output": {"type": "object"}}
        runtime = SecureSkillRuntime(
            environment="test", schema_validator=lambda schema, value: False,
            audit_sink=lambda event: self.audit.append(event),
        )
        result = self.run_gateway(schemas=schemas, runtime=runtime)
        self.assertEqual(result["steps"][0]["error_type"], "ContractRejected")
        self.assertEqual(result["completed_skill_count"], 0)

    def test_approval_requires_host_authorizer_and_audit(self):
        self.case["approval_requests"][0].update({
            "decision": "approve", "approver_id": "untrusted-claim",
            "approver_role": "qualified_reviewer",
        })
        result = self.run_gateway()
        self.assertEqual(result["status"], "needs_review")
        self.assertEqual(result["steps"][7]["status"], "failed")
        self.assertEqual(self.approval_events, [])

    def test_authorized_approval_is_audited_with_host_context(self):
        self.case["approval_requests"][0].update({
            "decision": "approve", "approver_id": "reviewer-claim",
            "approver_role": "qualified_reviewer",
        })
        seen = []
        result = self.run_gateway(
            approval_authorizer=lambda item, ctx: seen.append((item["approval_id"], ctx.tenant_id)) or True,
        )
        self.assertEqual(result["completed_skill_count"], 10)
        self.assertEqual(seen, [("APR-001", "tenant-alpha")])
        self.assertEqual(len(self.approval_events), 2)
        self.assertEqual(self.approval_events[-1]["authorization_status"], "authorized")

    def test_approval_fails_if_audit_sink_does_not_confirm(self):
        self.case["approval_requests"][0]["decision"] = "approve"
        result = self.run_gateway(
            approval_authorizer=lambda item, ctx: True,
            approval_audit_sink=lambda event: False,
        )
        self.assertEqual(result["steps"][7]["status"], "failed")
        self.assertEqual(result["steps"][7]["error_type"], "PermissionError")


if __name__ == "__main__":
    unittest.main()
