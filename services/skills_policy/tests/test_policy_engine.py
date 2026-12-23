import unittest
from types import SimpleNamespace
from policy_engine import SkillPolicyEngine, SkillPolicyError
TENANT="11111111-1111-4111-8111-111111111111"
ACTOR="22222222-2222-4222-8222-222222222222"
OTHER="33333333-3333-4333-8333-333333333333"
def principal():
    return SimpleNamespace(tenant_id=TENANT,account_id=ACTOR,permissions={"skills.execute","battery.read"},
        mfa_authenticated=True,authentication_time=1000,
        context=SimpleNamespace(tenant_id=TENANT,actor_id=ACTOR,environment="test",
            granted_data_classes={"internal","confidential"}))
class PolicyEngineTests(unittest.TestCase):
    def setUp(self):
        self.policy={"tenant_id":TENANT,"status":"active","skill_id":"axis.demo.skill","skill_version":"1.2.3",
            "allowed_scopes":["battery.read"],"allowed_data_classes":["internal"],
            "max_cost_per_call_minor":250,"max_spend_minor":1000,"max_calls":10,"currency":"GBP",
            "period_key":"2026-12","require_mfa":True,"max_authentication_age_seconds":3600,
            "human_approval_required":False}
        self.usage={"tenant_id":TENANT,"calls":2,"spend_minor":300}; self.audits=[]
        self.approval={"tenant_id":TENANT,"status":"approved","skill_id":"axis.demo.skill",
            "skill_version":"1.2.3","input_sha256":None,"expires_at":2000,
            "approver_id":OTHER,"mfa_authenticated":True}
        self.engine=SkillPolicyEngine(policy_get=lambda *a:self.policy,usage_get=lambda *a:self.usage,
            approval_get=lambda *a:self.approval,audit_append=lambda e:self.audits.append(e))
    def evaluate(self,**kw):
        args=dict(principal=principal(),now=1100,skill_id="axis.demo.skill",skill_version="1.2.3",
            input_payload={"asset":"A1"},requested_scopes=["battery.read"],
            requested_data_classes=["internal"],estimated_cost_minor=100,currency="GBP")
        args.update(kw); return self.engine.evaluate(**args)
    def test_allow_is_audited(self):
        r=self.evaluate(); self.assertEqual(r["decision"],"allow")
        self.assertEqual(self.audits[-1]["event_type"],"skills.policy.decision.allowed")
    def test_cross_tenant_policy_denied(self):
        self.policy["tenant_id"]=OTHER
        with self.assertRaisesRegex(SkillPolicyError,"tenant mismatch"): self.evaluate()
    def test_inactive_policy_denied(self):
        self.policy["status"]="suspended"
        with self.assertRaisesRegex(SkillPolicyError,"no active policy"): self.evaluate()
    def test_scope_escalation_denied(self):
        with self.assertRaisesRegex(SkillPolicyError,"exceed tenant policy"):
            self.evaluate(requested_scopes=["battery.read","billing.write"])
    def test_principal_scope_denied(self):
        p=principal(); p.permissions={"skills.execute"}
        with self.assertRaisesRegex(SkillPolicyError,"principal lacks"): self.evaluate(principal=p)
    def test_data_class_escalation_denied(self):
        with self.assertRaisesRegex(SkillPolicyError,"exceed tenant policy"):
            self.evaluate(requested_data_classes=["confidential"])
    def test_per_call_limit_denied(self):
        with self.assertRaisesRegex(SkillPolicyError,"per-call"): self.evaluate(estimated_cost_minor=251)
    def test_total_budget_denied(self):
        self.usage["spend_minor"]=950
        with self.assertRaisesRegex(SkillPolicyError,"budget"): self.evaluate(estimated_cost_minor=100)
    def test_call_quota_denied(self):
        self.usage["calls"]=10
        with self.assertRaisesRegex(SkillPolicyError,"quota"): self.evaluate()
    def test_currency_mismatch_denied(self):
        with self.assertRaisesRegex(SkillPolicyError,"currency"): self.evaluate(currency="USD")
    def test_mfa_required(self):
        p=principal(); p.mfa_authenticated=False
        with self.assertRaises(Exception): self.evaluate(principal=p)
    def test_exact_human_approval(self):
        self.policy["human_approval_required"]=True
        self.approval["input_sha256"]=self.engine._digest({"asset":"A1"})
        self.assertTrue(self.evaluate(approval_reference="approval-123")["approval_required"])
    def test_missing_human_approval(self):
        self.policy["human_approval_required"]=True
        with self.assertRaisesRegex(SkillPolicyError,"human approval is required"): self.evaluate()
    def test_expired_approval(self):
        self.policy["human_approval_required"]=True
        self.approval.update(input_sha256=self.engine._digest({"asset":"A1"}),expires_at=1000)
        with self.assertRaisesRegex(SkillPolicyError,"approval is invalid"): self.evaluate(approval_reference="approval-123")
    def test_audit_failure_fails_closed(self):
        e=SkillPolicyEngine(policy_get=lambda *a:self.policy,usage_get=lambda *a:self.usage,
            approval_get=None,audit_append=lambda x:(_ for _ in ()).throw(RuntimeError()))
        with self.assertRaisesRegex(SkillPolicyError,"audit failed"):
            e.evaluate(principal=principal(),now=1100,skill_id="axis.demo.skill",skill_version="1.2.3",
                input_payload={},requested_scopes=["battery.read"],requested_data_classes=["internal"])
if __name__=="__main__": unittest.main()
