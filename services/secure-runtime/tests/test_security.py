import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "secure-runtime" / "src"))

from security import (
    ContractRejected, ExecutionContext, HashChainAudit, PolicyDenied,
    SecureSkillRuntime, SkillDescriptor,
)

INPUT_SCHEMA = {"type": "object"}
OUTPUT_SCHEMA = {"type": "object"}
VALIDATOR = lambda schema, value: isinstance(value, dict)
DESCRIPTOR = SkillDescriptor(
    skill_id="axis.foundational.demo", version="0.1.0",
    lifecycle_status="draft", commercial_use_allowed=False,
    required_scopes=("mobility:read",), data_classes=("internal",),
    risk_classification="low", human_approval_required=False,
)
CONTEXT = ExecutionContext(
    tenant_id="tenant-a", actor_id="actor-a", request_id="req-001",
    correlation_id="corr-001", granted_scopes=("mobility:read",),
    granted_data_classes=("internal",), environment="test",
)


class SecureRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.audit = HashChainAudit()
        self.runtime = SecureSkillRuntime(
            environment="test", schema_validator=VALIDATOR,
            audit_sink=lambda event: self.audit.append(event),
        )
        self.calls = []
        self.handler = lambda payload, context: self.calls.append(context.tenant_id) or {"ok": True}

    def invoke(self, descriptor=DESCRIPTOR, context=CONTEXT, handler=None, payload=None, validator=None):
        runtime = self.runtime
        if validator is not None:
            runtime = SecureSkillRuntime(
                environment="test", schema_validator=validator,
                audit_sink=lambda event: self.audit.append(event),
            )
        return runtime.invoke(
            descriptor=descriptor, context=context, handler=handler or self.handler,
            payload=payload or {"value": 1},
            input_schema=INPUT_SCHEMA, output_schema=OUTPUT_SCHEMA,
        )

    def test_valid_test_invocation_runs_and_audits(self):
        self.assertEqual(self.invoke(), {"ok": True})
        self.assertEqual(self.calls, ["tenant-a"])
        self.assertTrue(self.audit.verify())
        self.assertEqual(len(self.audit.events), 2)

    def test_missing_permission_scope_is_denied(self):
        context = ExecutionContext(**{**CONTEXT.__dict__, "granted_scopes": ()})
        with self.assertRaises(PolicyDenied):
            self.invoke(context=context)
        self.assertEqual(self.calls, [])

    def test_missing_data_class_grant_is_denied(self):
        context = ExecutionContext(**{**CONTEXT.__dict__, "granted_data_classes": ()})
        with self.assertRaises(PolicyDenied):
            self.invoke(context=context)

    def test_environment_mismatch_is_denied(self):
        context = ExecutionContext(**{**CONTEXT.__dict__, "environment": "production"})
        with self.assertRaises(PolicyDenied):
            self.invoke(context=context)

    def test_network_access_is_denied(self):
        descriptor = SkillDescriptor(**{**DESCRIPTOR.__dict__, "network_access": True})
        with self.assertRaises(PolicyDenied):
            self.invoke(descriptor=descriptor)

    def test_production_requires_release_approval(self):
        runtime = SecureSkillRuntime(
            environment="production", schema_validator=VALIDATOR,
            audit_sink=lambda event: True, production_release_approved=False,
        )
        context = ExecutionContext(**{**CONTEXT.__dict__, "environment": "production"})
        with self.assertRaises(PolicyDenied):
            runtime.invoke(descriptor=DESCRIPTOR, context=context, handler=self.handler,
                           payload={"x": 1}, input_schema=INPUT_SCHEMA, output_schema=OUTPUT_SCHEMA)

    def test_production_blocks_draft_or_unlicensed_skill(self):
        runtime = SecureSkillRuntime(
            environment="production", schema_validator=VALIDATOR,
            audit_sink=lambda event: True, production_release_approved=True,
        )
        context = ExecutionContext(**{**CONTEXT.__dict__, "environment": "production"})
        published = SkillDescriptor(**{**DESCRIPTOR.__dict__, "lifecycle_status": "published"})
        with self.assertRaises(PolicyDenied):
            runtime.invoke(descriptor=published, context=context, handler=self.handler,
                           payload={"x": 1}, input_schema=INPUT_SCHEMA, output_schema=OUTPUT_SCHEMA)

    def test_schema_failure_blocks_handler(self):
        with self.assertRaises(ContractRejected):
            self.invoke(validator=lambda schema, value: False)
        self.assertEqual(self.calls, [])

    def test_non_mapping_handler_output_is_rejected(self):
        with self.assertRaises(ContractRejected):
            self.invoke(handler=lambda payload, context: ["not", "an", "object"])

    def test_oversized_payload_is_rejected(self):
        runtime = SecureSkillRuntime(
            environment="test", schema_validator=VALIDATOR,
            audit_sink=lambda event: self.audit.append(event), max_payload_bytes=16,
        )
        with self.assertRaises(ContractRejected):
            runtime.invoke(descriptor=DESCRIPTOR, context=CONTEXT, handler=self.handler,
                           payload={"value": "x" * 100}, input_schema=INPUT_SCHEMA, output_schema=OUTPUT_SCHEMA)
        self.assertEqual(self.calls, [])

    def test_excessive_nesting_is_rejected(self):
        value = {"x": 1}
        for _ in range(35):
            value = {"x": value}
        with self.assertRaises(ContractRejected):
            self.invoke(payload=value)
        self.assertEqual(self.calls, [])

    def test_human_approval_required_skill_is_blocked(self):
        descriptor = SkillDescriptor(**{**DESCRIPTOR.__dict__, "human_approval_required": True})
        with self.assertRaises(PolicyDenied):
            self.invoke(descriptor=descriptor)

    def test_hash_chain_detects_mutation(self):
        self.audit.append({"event_type": "one"})
        self.audit.append({"event_type": "two"})
        self.assertTrue(self.audit.verify())
        self.audit._events[0]["tenant_id"] = "tampered"
        self.assertFalse(self.audit.verify())


if __name__ == "__main__":
    unittest.main()
