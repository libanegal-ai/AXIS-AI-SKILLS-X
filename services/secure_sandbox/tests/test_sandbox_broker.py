import unittest
from sandbox_broker import SecureSandboxBroker, SandboxRejected
TENANT="11111111-1111-4111-8111-111111111111"
ACTOR="22222222-2222-4222-8222-222222222222"
class FakeJobs:
    def __init__(self): self.items={}
    def get(self,t,k): return self.items.get((t,k))
    def reserve(self,**kw):
        k=(kw["tenant_id"],kw["idempotency_key"])
        if k in self.items: return False
        self.items[k]={**kw,"status":"running"}; return True
    def complete(self,t,k,*,result,status):
        self.items[(t,k)].update({"result":result,"status":status})
class FakeBackend:
    def __init__(self,result=None):
        self.calls=[]; self.result=result or {"status":"succeeded","execution_id":"job-0001",
            "output":{"ok":True},"cleanup_confirmed":True,"isolation_profile":"container_or_vm"}
    def run(self,spec): self.calls.append(spec); return self.result
class BrokerTests(unittest.TestCase):
    def setUp(self):
        self.backend=FakeBackend(); self.jobs=FakeJobs(); self.events=[]
        self.broker=SecureSandboxBroker(backend=self.backend,job_store=self.jobs,audit_append=lambda e:self.events.append(e))
        self.request={"tenant_id":TENANT,"actor_id":ACTOR,"skill_id":"axis.demo.skill",
            "skill_version":"0.1.0","package_bytes":b"package","manifest":{"skill":{}},
            "input":{"x":1},"timeout_seconds":30,"memory_mb":128,
            "network_allowlist":[],"idempotency_key":"request-0001"}
    def test_delegates_with_restricted_spec_and_audit(self):
        r=self.broker.execute(**self.request); self.assertEqual(r["status"],"succeeded")
        self.assertEqual(self.backend.calls[0].memory_mb,128)
        self.assertFalse(self.backend.calls[0].network_enabled)
        self.assertEqual(self.events[0]["event_type"],"sandbox.execution.started")
    def test_network_denied(self):
        self.request["network_allowlist"]=["api.example.test"]
        with self.assertRaisesRegex(SandboxRejected,"network egress"): self.broker.execute(**self.request)
        self.assertEqual(self.backend.calls,[])
    def test_invalid_tenant_denied(self):
        self.request["tenant_id"]="bad"
        with self.assertRaisesRegex(SandboxRejected,"tenant UUID"): self.broker.execute(**self.request)
    def test_resource_limits_enforced(self):
        self.request["memory_mb"]=4096
        with self.assertRaisesRegex(SandboxRejected,"memory_mb"): self.broker.execute(**self.request)
        self.request["memory_mb"]=128; self.request["timeout_seconds"]=301
        with self.assertRaisesRegex(SandboxRejected,"timeout"): self.broker.execute(**self.request)
    def test_cleanup_must_be_confirmed(self):
        self.backend.result["cleanup_confirmed"]=False
        with self.assertRaisesRegex(SandboxRejected,"cleanup"): self.broker.execute(**self.request)
    def test_unconfirmed_cleanup_remains_non_terminal_for_reconciliation(self):
        self.backend.result["cleanup_confirmed"]=False
        with self.assertRaises(SandboxRejected):
            self.broker.execute(**self.request)
        job=self.jobs.items[(TENANT,"request-0001")]
        self.assertEqual(job["status"],"running")
        self.assertEqual(self.events[-1]["event_type"],"sandbox.execution.reconciliation_required")
    def test_isolation_profile_required(self):
        self.backend.result["isolation_profile"]="process"
        with self.assertRaisesRegex(SandboxRejected,"isolation profile"): self.broker.execute(**self.request)
    def test_output_limit_enforced(self):
        backend=FakeBackend({"status":"succeeded","execution_id":"job-2","output":{"x":"z"*2000},
            "cleanup_confirmed":True,"isolation_profile":"container_or_vm"})
        broker=SecureSandboxBroker(backend=backend,job_store=self.jobs,audit_append=lambda e:None,max_output_bytes=100)
        with self.assertRaisesRegex(SandboxRejected,"output exceeds"): broker.execute(**self.request)
    def test_idempotent_replay(self):
        a=self.broker.execute(**self.request); b=self.broker.execute(**self.request)
        self.assertEqual(a,b); self.assertEqual(len(self.backend.calls),1)
    def test_key_cannot_bind_different_input(self):
        self.broker.execute(**self.request); self.request["input"]={"x":2}
        with self.assertRaisesRegex(SandboxRejected,"different content"): self.broker.execute(**self.request)
    def test_test_environment_only(self):
        with self.assertRaisesRegex(ValueError,"restricted to test"):
            SecureSandboxBroker(backend=self.backend,job_store=self.jobs,audit_append=lambda e:None,environment="production")
    def test_required_adapters(self):
        with self.assertRaises(TypeError):
            SecureSandboxBroker(backend=object(),job_store=self.jobs,audit_append=lambda e:None)
if __name__=="__main__": unittest.main()
