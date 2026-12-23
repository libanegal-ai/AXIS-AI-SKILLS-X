import unittest
from trusted_dispatcher import TrustedExecutionDispatcher, TrustedDispatcherError

TENANT="11111111-1111-4111-8111-111111111111"
ACTOR="22222222-2222-4222-8222-222222222222"
JOB="33333333-3333-4333-8333-333333333333"
SPEC="a"*64

class Store:
    def __init__(self):
        self.events=[{"outbox_id":"44444444-4444-4444-8444-444444444444",
          "payload":{"job_id":JOB,"tenant_id":TENANT,"actor_id":ACTOR,
            "skill_id":"axis.demo","skill_version":"1.0.0",
            "input_sha256":"b"*64,"package_sha256":"c"*64,
            "execution_spec":{"network":False},"execution_spec_sha256":SPEC}}]
        self.accepted=None; self.record=None; self.ack_fail=True
    def claim_dispatch(self,**kwargs): return list(self.events)
    def record_backend_acceptance(self,**kwargs): self.accepted=kwargs
    def acknowledge_dispatch(self,**kwargs):
        if self.ack_fail:
            self.ack_fail=False
            raise RuntimeError("simulated crash before outbox acknowledgement")
        self.events=[]
    def get_backend_execution(self,**kwargs): return self.record
    def record_backend_result(self,**kwargs): self.record.update(kwargs)

class Backend:
    def __init__(self):
        self.calls=0; self.execution_id="durable-exec-01"; self.container_removed=False
    def create_or_get(self,**kwargs):
        self.calls+=1
        return {"execution_id":self.execution_id}
    def get_result(self,**kwargs):
        if not self.container_removed: raise RuntimeError("test requires removed container")
        return {"status":"succeeded","output":{"answer":42},
                "cleanup_confirmed":True}

class DispatcherTests(unittest.TestCase):
    def setUp(self):
        self.store=Store(); self.backend=Backend()
        self.dispatcher=TrustedExecutionDispatcher(store=self.store,backend=self.backend)
    def test_dispatch_crash_retry_reuses_same_backend_execution(self):
        first=self.dispatcher.dispatch_once(tenant_id=TENANT)
        self.assertEqual(first["unresolved"],1)
        second=self.dispatcher.dispatch_once(tenant_id=TENANT)
        self.assertEqual(second["accepted"],1)
        self.assertEqual(self.backend.calls,2)
        self.assertEqual(self.store.accepted["backend_execution_id"],"durable-exec-01")
    def test_tenant_mismatch_is_not_dispatched(self):
        self.store.events[0]["payload"]["tenant_id"]="99999999-9999-4999-8999-999999999999"
        result=self.dispatcher.dispatch_once(tenant_id=TENANT)
        self.assertEqual(result["unresolved"],1)
        self.assertEqual(self.backend.calls,0)
    def test_persistent_result_is_available_after_container_removal(self):
        self.store.record={"execution_id":"durable-exec-01",
          "execution_spec_sha256":SPEC}
        self.backend.container_removed=True
        result=self.dispatcher.capture_result(tenant_id=TENANT,actor_id=ACTOR,job_id=JOB)
        self.assertEqual(result["status"],"succeeded")
        self.assertTrue(self.store.record["cleanup_confirmed"])
    def test_result_capture_requires_backend_acceptance(self):
        with self.assertRaises(TrustedDispatcherError):
            self.dispatcher.capture_result(tenant_id=TENANT,actor_id=ACTOR,job_id=JOB)

if __name__=="__main__": unittest.main()
