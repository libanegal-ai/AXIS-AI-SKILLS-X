import unittest
from types import SimpleNamespace
from pipeline import SkillExecutionPipeline, SkillPipelineError

TENANT="11111111-1111-4111-8111-111111111111"
ACTOR="22222222-2222-4222-8222-222222222222"
class Validator:
    def validate(self,m):
        if not isinstance(m,dict) or "skill" not in m or "permissions" not in m: raise ValueError()
class Policy:
    def __init__(self): self.calls=[]
    def evaluate(self,**kw): self.calls.append(kw); return {"decision":"allow"}
class Runtime:
    def __init__(self): self.calls=[]
    def execute(self,**kw): self.calls.append(kw); return {"sandbox_status":"succeeded"}
class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.record={"tenant_id":TENANT,"skill_id":"axis.demo.skill","skill_version":"1.0.0",
            "lifecycle_status":"approved_for_testing","manifest":{"skill":{"id":"axis.demo.skill","version":"1.0.0"},
            "permissions":{"scopes":["battery.read"],"dataClasses":["internal"]}}}
        self.policy=Policy(); self.runtime=Runtime()
        self.pipeline=SkillExecutionPipeline(registry_get=lambda *a:self.record,
            manifest_validator=Validator(),policy_engine=self.policy,runtime=self.runtime)
        self.principal=SimpleNamespace(tenant_id=TENANT)
    def invoke(self):
        return self.pipeline.execute(principal=self.principal,now=100,skill_id="axis.demo.skill",
            skill_version="1.0.0",input_payload={"asset":"A"},idempotency_key="request-1234")
    def test_manifest_scopes_and_data_classes_are_derived(self):
        result=self.invoke()
        self.assertEqual(result["execution"]["sandbox_status"],"succeeded")
        self.assertEqual(self.policy.calls[0]["requested_scopes"],["battery.read"])
        self.assertEqual(self.policy.calls[0]["requested_data_classes"],["internal"])
        self.assertEqual(len(self.runtime.calls),1)
    def test_policy_denial_prevents_runtime_dispatch(self):
        self.policy.evaluate=lambda **kw:(_ for _ in ()).throw(PermissionError("denied"))
        with self.assertRaisesRegex(SkillPipelineError,"policy denied"): self.invoke()
        self.assertEqual(self.runtime.calls,[])
    def test_cross_tenant_registry_record_rejected(self):
        self.record["tenant_id"]="33333333-3333-4333-8333-333333333333"
        with self.assertRaisesRegex(SkillPipelineError,"tenant mismatch"): self.invoke()
        self.assertEqual(self.policy.calls,[])
    def test_unapproved_skill_rejected(self):
        self.record["lifecycle_status"]="draft"
        with self.assertRaisesRegex(SkillPipelineError,"approved_for_testing"): self.invoke()
        self.assertEqual(self.policy.calls,[])
if __name__=="__main__": unittest.main()
