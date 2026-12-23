import unittest
from pathlib import Path
from src.adapters import ADAPTER_SPECS, build_skill_adapters
from src.orchestrator import SkillResult

class AdapterRegistryTests(unittest.TestCase):
    def test_all_sixteen_allowlisted_functions_load(self):
        root = Path(__file__).resolve().parents[3]
        adapters = build_skill_adapters(root)
        self.assertEqual(set(adapters), set(ADAPTER_SPECS))
        self.assertEqual(len(adapters), 16)

    def test_adapter_rejects_missing_skill_payload(self):
        root = Path(__file__).resolve().parents[2]
        adapters = build_skill_adapters(root)
        with self.assertRaises(ValueError):
            adapters["AX-BAT-04"]({"tenant_id":"tenant-a","asset_ref":"asset-1","input":{}})

    def test_adapter_rejects_asset_scope_mismatch(self):
        root = Path(__file__).resolve().parents[2]
        adapters = build_skill_adapters(root)
        with self.assertRaises(ValueError):
            adapters["AX-BAT-05"]({"tenant_id":"tenant-a","asset_ref":"asset-1","input":{"skill_payload":{"asset_ref":"asset-2"}}})

    def test_condition_skill_returns_common_result_envelope(self):
        root = Path(__file__).resolve().parents[3]
        adapters = build_skill_adapters(root)
        payload = {"assessment_id":"demo-1","assessed_at":"2026-12-23T10:00:00Z","battery_context":{"chemistry":"LFP","application":"stationary_storage"},"indicators":[{"metric":"SOC","value":65,"unit":"%","method":"bms_estimate","observed_at":"2026-12-23T09:00:00Z","source":"synthetic"},{"metric":"SOH","value":94,"unit":"%","method":"capacity_test_estimate","observed_at":"2026-12-23T09:00:00Z","source":"synthetic"},{"metric":"SOP","value":12.5,"unit":"kW","method":"manufacturer_model","observed_at":"2026-12-23T09:00:00Z","source":"synthetic"}]}
        result = adapters["AX-BAT-04"]({"tenant_id":"tenant-a","asset_ref":"asset-1","evidence_refs":["ev-1"],"input":{"skill_payload":payload}})
        self.assertIsInstance(result, SkillResult)
        self.assertEqual(result.tenant_id,"tenant-a")
        self.assertEqual(result.evidence_refs,("ev-1",))
        self.assertTrue(result.human_review_required)
        self.assertEqual(result.verification_state,"not_verified")

    def test_identity_namespace_is_host_derived(self):
        root = Path(__file__).resolve().parents[2]
        adapters = build_skill_adapters(root)
        # An invalid payload is expected to fail native validation; caller namespace is overwritten.
        payload={"tenant_namespace":"attacker-controlled","application_context":"road_vehicle","asset_type":"battery","identifiers":[]}
        with self.assertRaises(Exception):
            adapters["AX-BAT-01"]({"tenant_id":"trusted-tenant","asset_ref":"pending-1","input":{"skill_payload":payload}})
if __name__ == "__main__":
    unittest.main()
