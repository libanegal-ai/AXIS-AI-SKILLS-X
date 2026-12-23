import unittest
from sandbox_reconciler import SandboxExecutionReconciler, ReconciliationError

TENANT="11111111-1111-4111-8111-111111111111"
JOB={"job_id":"job-1","idempotency_key":"request-0001","execution_id":"exec-1"}
class Store:
    def __init__(self,jobs=None): self.jobs=list(jobs or []); self.completed=[]
    def claim_stale(self,**kwargs): return self.jobs
    def complete(self,tenant,key,*,result,status):
        self.completed.append((tenant,key,result,status))
class Backend:
    def __init__(self,record): self.record=record; self.calls=[]
    def lookup(self,**kwargs): self.calls.append(kwargs); return self.record
class ReconcilerTests(unittest.TestCase):
    def setUp(self):
        self.events=[]
    def make(self,record,jobs=None):
        self.store=Store([dict(JOB)] if jobs is None else jobs)
        self.backend=Backend(record)
        return SandboxExecutionReconciler(job_store=self.store,backend=self.backend,
            audit_append=lambda event:self.events.append(event))
    def test_terminal_success_is_completed_once_without_resubmission(self):
        r=self.make({"status":"succeeded","execution_id":"exec-1","output":{"ok":True},
            "cleanup_confirmed":True,"isolation_profile":"container_or_vm"})
        result=r.reconcile(tenant_id=TENANT)
        self.assertEqual(result["completed"],1)
        self.assertEqual(len(self.store.completed),1)
        self.assertEqual(self.backend.calls[0]["idempotency_key"],"request-0001")
    def test_unknown_backend_state_remains_unresolved(self):
        r=self.make({"status":"unknown"})
        result=r.reconcile(tenant_id=TENANT)
        self.assertEqual(result["unresolved"],1)
        self.assertEqual(self.store.completed,[])
    def test_execution_id_mismatch_is_rejected(self):
        r=self.make({"status":"succeeded","execution_id":"other","output":{},
            "cleanup_confirmed":True,"isolation_profile":"container_or_vm"})
        result=r.reconcile(tenant_id=TENANT)
        self.assertEqual(result["rejected"],1)
        self.assertEqual(self.store.completed,[])
    def test_cleanup_confirmation_required(self):
        r=self.make({"status":"succeeded","execution_id":"exec-1","output":{},
            "cleanup_confirmed":False,"isolation_profile":"container_or_vm"})
        result=r.reconcile(tenant_id=TENANT)
        self.assertEqual(result["rejected"],1)
    def test_output_size_is_bounded(self):
        r=self.make({"status":"succeeded","execution_id":"exec-1","output":{"x":"a"*20},
            "cleanup_confirmed":True,"isolation_profile":"container_or_vm"})
        r.max_output_bytes=10
        result=r.reconcile(tenant_id=TENANT)
        self.assertEqual(result["rejected"],1)
    def test_backend_error_is_unresolved_and_never_retried(self):
        class Broken:
            def lookup(self,**kwargs): raise TimeoutError()
        store=Store([dict(JOB)])
        r=SandboxExecutionReconciler(job_store=store,backend=Broken(),
            audit_append=lambda event:self.events.append(event))
        result=r.reconcile(tenant_id=TENANT)
        self.assertEqual(result["unresolved"],1)
        self.assertEqual(store.completed,[])
    def test_cleanup_pending_backend_remains_unresolved(self):
        r=self.make({"status":"cleanup_pending","execution_id":"exec-1",
            "output":{"ok":True},"cleanup_confirmed":False})
        result=r.reconcile(tenant_id=TENANT)
        self.assertEqual(result["unresolved"],1)
        self.assertEqual(self.store.completed,[])
    def test_no_jobs_is_noop(self):
        r=self.make({},jobs=[])
        self.assertEqual(r.reconcile(tenant_id=TENANT)["claimed"],0)
    def test_requires_lookup_not_execute(self):
        class UnsafeBackend:
            def run(self,*a): raise AssertionError("must not execute")
        with self.assertRaises(TypeError):
            SandboxExecutionReconciler(job_store=Store(),backend=UnsafeBackend(),
                audit_append=lambda event:None)
if __name__=="__main__": unittest.main()
