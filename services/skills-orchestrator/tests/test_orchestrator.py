import hashlib, json, unittest
from types import SimpleNamespace
from orchestrator import SkillOrchestrator, SkillOrchestrationError

TENANT="11111111-1111-4111-8111-111111111111"
ACTOR="22222222-2222-4222-8222-222222222222"
MANIFEST={"skill":{"id":"axis.demo.skill","version":"1.0.0"},
          "permissions":{"scopes":["skills.execute"],"dataClasses":["internal"]}}
class Policy:
    def __init__(self): self.calls=[]; self.allow=True
    def evaluate(self,**kw):
        self.calls.append(kw)
        if not self.allow: raise ValueError("denied")
        digest=hashlib.sha256(json.dumps(kw["input_payload"],sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
        return {"decision":"allow","tenant_id":TENANT,"actor_id":ACTOR,
                "skill_id":"axis.demo.skill","skill_version":"1.0.0","input_sha256":digest}
class Runtime:
    def __init__(self): self.calls=[]
    def execute(self,**kw): self.calls.append(kw); return {"sandbox_status":"succeeded","output":{"ok":True}}
class Tests(unittest.TestCase):
    def setUp(self):
        self.principal=SimpleNamespace(tenant_id=TENANT,account_id=ACTOR,
            context=SimpleNamespace(tenant_id=TENANT,actor_id=ACTOR,environment="test"))
        self.record={"tenant_id":TENANT,"skill_id":"axis.demo.skill","skill_version":"1.0.0",
            "lifecycle_status":"approved_for_testing","manifest":MANIFEST,
            "package_sha256":"a"*64,"manifest_sha256":"b"*64}
        self.policy=Policy(); self.runtime=Runtime(); self.events=[]; self.settlements=[]
        self.subject=SkillOrchestrator(registry_get=lambda *a:self.record,
            policy_engine=self.policy,execution_engine=self.runtime,
            cost_estimator=lambda **kw:{"estimated_cost_minor":25,"currency":"GBP"},
            quota_reserve=lambda **kw:{"status":"reserved","reservation_id":"res-1"},
            quota_settle=lambda **kw:self.settlements.append(kw),
            recovery_register=lambda **kw:"recovery-case-1",
            audit_append=lambda e:self.events.append(e),clock=lambda:2000)
    def call(self,**kw):
        args={"principal":self.principal,"skill_id":"axis.demo.skill",
            "skill_version":"1.0.0","input_payload":{"asset":"A1"},
            "idempotency_key":"idem-key-0000001"}
        args.update(kw); return self.subject.execute(**args)
    def test_policy_quota_runtime_settlement_order(self):
        out=self.call()
        self.assertEqual(out["quota_status"],"settled")
        self.assertEqual(len(self.policy.calls),1); self.assertEqual(len(self.runtime.calls),1)
        self.assertEqual(self.settlements[0]["status"],"settled")
        self.assertEqual(self.events[-1]["event_type"],"skills.orchestration.execution_settlement_requested")
    def test_recovery_registration_failure_cancels_and_blocks_dispatch(self):
        self.subject.recovery_register=lambda **kw:(_ for _ in ()).throw(RuntimeError("recovery store offline"))
        with self.assertRaisesRegex(SkillOrchestrationError,"recovery registration failed"):
            self.call()
        self.assertEqual(self.runtime.calls,[])
        self.assertEqual(self.settlements[0]["status"],"cancelled_before_dispatch")

    def test_atomic_recovery_case_from_quota_adapter_skips_fallback(self):
        self.subject.recovery_register=lambda **kw:(_ for _ in ()).throw(AssertionError("fallback must not run"))
        self.subject.reserve=lambda **kw:{"status":"reserved","reservation_id":"res-atomic",
            "recovery_case_id":"recovery-atomic-1"}
        result=self.call()
        self.assertEqual(result["recovery_case_id"],"recovery-atomic-1")
        self.assertEqual(len(self.runtime.calls),1)

    def test_missing_atomic_case_and_fallback_blocks_dispatch(self):
        self.subject.recovery_register=None
        with self.assertRaisesRegex(SkillOrchestrationError,"recovery registration failed"):
            self.call()
        self.assertEqual(self.runtime.calls,[])
        self.assertEqual(self.settlements[0]["status"],"cancelled_before_dispatch")

    def test_policy_denial_never_reserves_or_executes(self):
        self.policy.allow=False
        with self.assertRaisesRegex(SkillOrchestrationError,"GCTI policy denied"): self.call()
        self.assertEqual(self.runtime.calls,[]); self.assertEqual(self.settlements,[])
    def test_cross_tenant_registry_denied(self):
        self.record["tenant_id"]="33333333-3333-4333-8333-333333333333"
        with self.assertRaisesRegex(SkillOrchestrationError,"tenant mismatch"): self.call()
        self.assertEqual(self.runtime.calls,[])
    def test_draft_skill_denied(self):
        self.record["lifecycle_status"]="draft"
        with self.assertRaisesRegex(SkillOrchestrationError,"not approved_for_testing"): self.call()
    def test_invalid_decision_binding_denied(self):
        self.policy.evaluate=lambda **kw:{"decision":"allow","tenant_id":"wrong"}
        with self.assertRaisesRegex(SkillOrchestrationError,"decision binding invalid"): self.call()
        self.assertEqual(self.runtime.calls,[])
    def test_quota_conflict_never_executes(self):
        self.subject.reserve=lambda **kw:{"status":"conflict"}
        with self.assertRaisesRegex(SkillOrchestrationError,"quota unavailable"): self.call()
        self.assertEqual(self.runtime.calls,[])
    def test_audit_failure_cancels_before_dispatch(self):
        self.subject.audit=lambda e:(_ for _ in ()).throw(RuntimeError("offline"))
        with self.assertRaisesRegex(SkillOrchestrationError,"pre-dispatch audit failed"): self.call()
        self.assertEqual(self.runtime.calls,[])
        self.assertEqual(self.settlements[0]["status"],"cancelled_before_dispatch")
    def test_runtime_transport_failure_leaves_reservation_for_recovery(self):
        self.subject.runtime.execute=lambda **kw:(_ for _ in ()).throw(RuntimeError("connection lost"))
        with self.assertRaisesRegex(SkillOrchestrationError,"outcome is unknown"): self.call()
        self.assertEqual(self.settlements,[])
        self.assertEqual(self.events[-1]["event_type"],"skills.orchestration.execution_outcome_unknown")
    def test_duplicate_idempotency_replay_never_dispatches_twice(self):
        calls={"count":0}
        def reserve(**kw):
            calls["count"]+=1
            if calls["count"]==1:
                return {"status":"reserved","reservation_id":"res-1"}
            return {"status":"replay","reservation_id":"res-1","existing_status":"settled"}
        self.subject.reserve=reserve
        self.call()
        with self.assertRaisesRegex(SkillOrchestrationError,"quota unavailable or idempotency"):
            self.call()
        self.assertEqual(len(self.runtime.calls),1)
        self.assertEqual(calls["count"],2)

    def test_settlement_failure_fences_replay_after_runtime_success(self):
        self.subject.settle=lambda **kw:(_ for _ in ()).throw(RuntimeError("database unavailable"))
        with self.assertRaisesRegex(SkillOrchestrationError,"reconcile reservation"):
            self.call()
        self.assertEqual(len(self.runtime.calls),1)
        # Simulate the durable idempotency row still being present after the outage.
        self.subject.reserve=lambda **kw:{"status":"replay","reservation_id":"res-1","existing_status":"reserved"}
        with self.assertRaisesRegex(SkillOrchestrationError,"quota unavailable or idempotency"):
            self.call()
        self.assertEqual(len(self.runtime.calls),1)

    def test_production_environment_blocked(self):
        self.principal.context.environment="production"
        with self.assertRaisesRegex(SkillOrchestrationError,"restricted to test"): self.call()
    def test_fractional_cost_rejected(self):
        self.subject.cost_estimator=lambda **kw:{"estimated_cost_minor":1.5,"currency":"GBP"}
        with self.assertRaisesRegex(SkillOrchestrationError,"non-negative integer"): self.call()
if __name__=="__main__": unittest.main()
