import unittest
from types import SimpleNamespace
from durable_docker_controller import DurableDockerBackendController

TENANT="11111111-1111-4111-8111-111111111111"
JOB="33333333-3333-4333-8333-333333333333"
ACTOR="22222222-2222-4222-8222-222222222222"
SPEC_HASH="a"*64

class Store:
    def __init__(self):
        self.accepted=[]; self.claimed=[]; self.results={}; self.released=[]
    def record_backend_acceptance(self,**kw): self.accepted.append(kw)
    def claim_backend_work(self,**kw): return self.claimed
    def release_backend_lease(self,**kw): self.released.append(kw)
    def record_container_created(self,**kw): self.results["container"]=kw
    def record_backend_result(self,**kw): self.results["result"]=kw
    def get_backend_execution(self,**kw):
        return {"execution_id":"axis-"+__import__("hashlib").sha256((TENANT+":"+JOB).encode()).hexdigest(),
                "status":"succeeded","output":{"ok":True},"cleanup_confirmed":True}

class FakeBackend:
    def __init__(self,recorder): self.recorder=recorder
    def run(self,spec):
        self.recorder.record_created(execution_id="container-id",
            labels={"io.axis.sandbox.tenant":TENANT,
                    "io.axis.sandbox.idempotency":spec.idempotency_key,
                    "io.axis.sandbox.job":spec.job_id})
        self.recorder.record_result(status="cleanup_pending",output={"ok":True},cleanup_confirmed=False)
        self.recorder.record_result(status="succeeded",output={"ok":True},cleanup_confirmed=True)
        return {"status":"succeeded","cleanup_confirmed":True}

class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.store=Store()
        self.spec=SimpleNamespace(tenant_id=TENANT,actor_id=ACTOR,
            idempotency_key="request-0001",package_sha256="b"*64,
            input_sha256="c"*64,package_bytes=b"package",input_payload={"x":1},
            skill_id="axis.test",skill_version="1.0.0",timeout_seconds=30,memory_mb=128)
        self.controller=DurableDockerBackendController(store=self.store,
            spec_resolver=lambda **kw:self.spec,
            backend_factory=lambda recorder:FakeBackend(recorder))
    def test_create_or_get_uses_stable_execution_identity(self):
        args=dict(tenant_id=TENANT,job_id=JOB,actor_id=ACTOR,skill_id="axis.test",
            skill_version="1.0.0",input_sha256="c"*64,package_sha256="b"*64,
            execution_spec={"network":False},execution_spec_sha256=SPEC_HASH)
        first=self.controller.create_or_get(**args)
        second=self.controller.create_or_get(**args)
        self.assertEqual(first,second)
        self.assertEqual(len(self.store.accepted),2)
    def test_worker_persists_result_through_recorder(self):
        execution="axis-"+__import__("hashlib").sha256((TENANT+":"+JOB).encode()).hexdigest()
        self.store.claimed=[{"job_id":JOB,"execution_id":execution,
                             "execution_spec_sha256":SPEC_HASH,"attempts":1,
                             "actor_id":ACTOR,"idempotency_key":"request-0001",
                             "skill_id":"axis.test","skill_version":"1.0.0",
                             "input_sha256":"c"*64,"package_sha256":"b"*64}]
        result=self.controller.run_once(tenant_id=TENANT)
        self.assertEqual(result["completed"],1)
        self.assertEqual(self.store.results["container"]["container_id"],"container-id")
        self.assertTrue(self.store.results["result"]["cleanup_confirmed"])
    def test_worker_rejects_wrong_tenant_spec(self):
        self.spec.tenant_id="99999999-9999-4999-8999-999999999999"
        self.store.claimed=[{"job_id":JOB,"execution_id":"exec",
                             "execution_spec_sha256":SPEC_HASH,"attempts":1,
                             "actor_id":ACTOR,"idempotency_key":"request-0001",
                             "skill_id":"axis.test","skill_version":"1.0.0",
                             "input_sha256":"c"*64,"package_sha256":"b"*64}]
        result=self.controller.run_once(tenant_id=TENANT)
        self.assertEqual(result["unresolved"],1)
        self.assertTrue(self.store.released)

if __name__=="__main__": unittest.main()
