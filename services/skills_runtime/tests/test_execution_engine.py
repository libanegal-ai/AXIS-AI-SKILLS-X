import hashlib
import io
import json
import unittest
import zipfile
from types import SimpleNamespace

from execution_engine import SkillExecutionEngine, SkillExecutionError
from manifest_validator import SkillManifestValidator
from package_verifier import SkillPackageVerifier


def canonical(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def package_for(manifest):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, separators=(",", ":"), ensure_ascii=False))
        z.writestr("skill.py", "# illustrative package payload; never executed by test")
    return b.getvalue()


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        with open("standards/skill-manifest/skill-manifest.schema.json", encoding="utf-8") as f:
            self.validator = SkillManifestValidator(json.load(f))
        self.manifest = {
            "manifestVersion": "1.0.0",
            "skill": {"id":"axis.demo.skill","name":"Demo","version":"0.1.0","summary":"Demo Skill","domain":"cross_domain","category":"test"},
            "publisher": {"publisherId":"axis-lab","name":"AXIS Lab"},
            "interfaces": {"inputSchema":{"type":"object"},"outputSchema":{"type":"object"}},
            "execution": {"mode":"request_response","timeoutSeconds":30,"idempotency":True,"networkAccess":False},
            "permissions": {"scopes":["skills.execute"],"dataClasses":["internal"],"tenantIsolationRequired":True},
            "risk": {"classification":"low","humanApprovalRequired":False},
            "licensing": {"spdxExpression":"MIT","commercialUseAllowed":True,"thirdPartyMaterialsReviewed":True},
            "lifecycle": {"status":"approved_for_testing","createdAt":"2026-12-23T00:00:00Z"}
        }
        self.package = package_for(self.manifest)
        self.record = {
            "tenant_id":"11111111-1111-4111-8111-111111111111",
            "skill_id":"axis.demo.skill","skill_version":"0.1.0",
            "lifecycle_status":"approved_for_testing","manifest":self.manifest,
            "package_sha256":hashlib.sha256(self.package).hexdigest(),
            "manifest_sha256":canonical(self.manifest)
        }
        self.principal = SimpleNamespace(
            tenant_id=self.record["tenant_id"], account_id="22222222-2222-4222-8222-222222222222",
            permissions={"skills.execute"}, mfa_authenticated=False, authentication_time=1000,
            context=SimpleNamespace(tenant_id=self.record["tenant_id"],
                actor_id="22222222-2222-4222-8222-222222222222",
                environment="test",granted_data_classes={"internal"})
        )
        self.calls=[]
        self.engine=SkillExecutionEngine(
            registry_get=lambda *a:self.record,
            package_get=lambda *a:self.package,
            manifest_validator=self.validator,
            package_verifier=SkillPackageVerifier(),
            sandbox_execute=lambda **kw:(self.calls.append(kw) or {"status":"succeeded","execution_id":"sbx-1","output":{"ok":True}}),
            approval_check=None,
            audit_append=lambda event:self.calls.append({"audit":event})
        )

    def run_skill(self):
        return self.engine.execute(principal=self.principal,now=1010,
            skill_id="axis.demo.skill",skill_version="0.1.0",
            input_payload={"query":"status"},idempotency_key="request-0001")

    def test_success_delegates_to_external_sandbox_and_audits(self):
        result=self.run_skill()
        self.assertEqual(result["sandbox_status"],"succeeded")
        self.assertEqual(result["output"],{"ok":True})
        self.assertEqual(self.calls[0]["timeout_seconds"],30)
        self.assertEqual(self.calls[-1]["audit"]["event_type"],"skills.execution.completed")

    def test_missing_sandbox_fails_closed(self):
        engine=SkillExecutionEngine(registry_get=lambda *a:self.record,package_get=lambda *a:self.package,
            manifest_validator=self.validator,package_verifier=SkillPackageVerifier(),
            sandbox_execute=None,approval_check=None,audit_append=lambda e:None)
        with self.assertRaisesRegex(SkillExecutionError,"no approved external sandbox"):
            engine.execute(principal=self.principal,now=1010,skill_id="axis.demo.skill",
                skill_version="0.1.0",input_payload={},idempotency_key="request-0001")

    def test_production_environment_blocked(self):
        self.principal.context.environment="production"
        with self.assertRaisesRegex(SkillExecutionError,"test environment"):
            self.run_skill()

    def test_cross_tenant_registry_record_rejected(self):
        self.record["tenant_id"]="33333333-3333-4333-8333-333333333333"
        with self.assertRaisesRegex(SkillExecutionError,"tenant mismatch"):
            self.run_skill()

    def test_unapproved_lifecycle_rejected(self):
        self.record["lifecycle_status"]="draft"
        with self.assertRaisesRegex(SkillExecutionError,"only approved_for_testing"):
            self.run_skill()

    def test_skill_permission_scope_required(self):
        self.manifest["permissions"]["scopes"]=["billing.write"]
        self.record["manifest"]=self.manifest
        self.record["manifest_sha256"]=canonical(self.manifest)
        self.package=package_for(self.manifest)
        self.record["package_sha256"]=hashlib.sha256(self.package).hexdigest()
        with self.assertRaisesRegex(SkillExecutionError,"lacks one or more"):
            self.run_skill()

    def test_human_approval_required(self):
        self.manifest["risk"]["humanApprovalRequired"]=True
        self.record["manifest"]=self.manifest
        self.record["manifest_sha256"]=canonical(self.manifest)
        self.package=package_for(self.manifest)
        self.record["package_sha256"]=hashlib.sha256(self.package).hexdigest()
        with self.assertRaisesRegex(SkillExecutionError,"human approval is required"):
            self.run_skill()

    def test_invalid_package_digest_rejected(self):
        self.record["package_sha256"]="0"*64
        with self.assertRaisesRegex(SkillExecutionError,"integrity verification failed"):
            self.run_skill()

    def test_non_request_response_mode_rejected(self):
        self.manifest["execution"]["mode"]="scheduled"
        self.record["manifest"]=self.manifest
        with self.assertRaisesRegex(SkillExecutionError,"request_response"):
            self.run_skill()

    def test_bad_idempotency_key_rejected(self):
        with self.assertRaisesRegex(SkillExecutionError,"idempotency_key"):
            self.engine.execute(principal=self.principal,now=1010,skill_id="axis.demo.skill",
                skill_version="0.1.0",input_payload={},idempotency_key="bad")

    def test_high_risk_requires_approval_adapter(self):
        self.manifest["risk"]["classification"]="high"
        self.record["manifest"]=self.manifest
        self.record["manifest_sha256"]=canonical(self.manifest)
        self.package=package_for(self.manifest)
        self.record["package_sha256"]=hashlib.sha256(self.package).hexdigest()
        with self.assertRaisesRegex(SkillExecutionError,"human approval is required"):
            self.run_skill()


    def test_runtime_integrates_with_secure_sandbox_broker(self):
        from sandbox_broker import SecureSandboxBroker
        class Jobs:
            def __init__(self): self.items={}
            def get(self,t,k): return self.items.get((t,k))
            def reserve(self,**kw):
                key=(kw["tenant_id"],kw["idempotency_key"])
                if key in self.items: return False
                self.items[key]={**kw,"status":"running"}
                return True
            def complete(self,t,k,*,result,status):
                self.items[(t,k)].update({"result":result,"status":status})
        class Backend:
            def __init__(self): self.calls=[]
            def run(self,spec):
                self.calls.append(spec)
                return {"status":"succeeded","execution_id":"container-job-01",
                    "output":{"ok":True},"cleanup_confirmed":True,
                    "isolation_profile":"container_or_vm"}
        backend, jobs, broker_events = Backend(), Jobs(), []
        broker=SecureSandboxBroker(backend=backend,job_store=jobs,
            audit_append=lambda event:broker_events.append(event))
        engine=SkillExecutionEngine(
            registry_get=lambda *a:self.record, package_get=lambda *a:self.package,
            manifest_validator=self.validator, package_verifier=SkillPackageVerifier(),
            sandbox_execute=None, sandbox_broker=broker, approval_check=None,
            audit_append=lambda event:self.calls.append({"runtime_audit":event}))
        result=engine.execute(principal=self.principal,now=1010,
            skill_id="axis.demo.skill",skill_version="0.1.0",
            input_payload={"query":"status"},idempotency_key="request-0002")
        self.assertEqual(result["sandbox_status"],"succeeded")
        self.assertEqual(result["sandbox_execution_id"],"container-job-01")
        self.assertEqual(len(backend.calls),1)
        self.assertEqual(broker_events[0]["event_type"],"sandbox.execution.started")
        self.assertEqual(broker_events[1]["event_type"],"sandbox.execution.completed")

    def test_runtime_rejects_two_sandbox_adapters(self):
        class Broker:
            def execute(self, **kwargs): return {"status":"succeeded"}
        with self.assertRaisesRegex(TypeError,"not both"):
            SkillExecutionEngine(registry_get=lambda *a:self.record,
                package_get=lambda *a:self.package, manifest_validator=self.validator,
                package_verifier=SkillPackageVerifier(), sandbox_execute=lambda **k:{},
                sandbox_broker=Broker(), approval_check=None, audit_append=lambda e:None)

if __name__ == "__main__":
    unittest.main()
