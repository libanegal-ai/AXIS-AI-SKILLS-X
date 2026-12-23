import hashlib, json, unittest
from services.secure_sandbox.src.execution_controller import (
    ExecutionControllerStoreError, PostgresExecutionControllerStore)

TENANT="11111111-1111-4111-8111-111111111111"
ACTOR="22222222-2222-4222-8222-222222222222"
INPUT={"x":1}
INPUT_SHA=hashlib.sha256(json.dumps(INPUT,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
PACKAGE_SHA="a"*64

class Cursor:
    def __init__(self, conn): self.conn=conn; self.rowcount=1; self.one=None; self.all=[]
    def execute(self, sql, params=None):
        q=" ".join(sql.split())
        if q.startswith("INSERT INTO axis_sandbox_jobs"):
            key=(params[0],params[1])
            if key in self.conn.jobs: self.one=None
            else:
                job="33333333-3333-4333-8333-333333333333"
                self.conn.jobs[key]=(job,params[2],params[3],params[4],params[5],params[6],"running")
                self.one=(job,)
        elif q.startswith("SELECT job_id::text,actor_id::text"):
            self.one=self.conn.jobs.get((params[0],params[1]))
        elif q.startswith("SELECT payload_json FROM axis_sandbox_dispatch_outbox"):
            matches=[x for x in self.conn.outbox if x[0]==params[0] and x[1]==params[1]]
            self.one=(json.loads(matches[0][2]),) if matches else None
        elif q.startswith("SELECT backend_record_id::text"):
            self.one=None
        elif q.startswith("INSERT INTO axis_sandbox_dispatch_outbox"):
            self.conn.outbox.append(params)
        elif q.startswith("INSERT INTO axis_sandbox_backend_executions"):
            self.one=("record-id",)
        elif q.startswith("UPDATE axis_sandbox_backend_executions SET status"):
            self.one=("record-id",)
        elif q.startswith("SELECT backend_record_id::text,backend_execution_id,status"):
            self.one=("record-id","docker-exec","succeeded",SPEC,{"result":1},"d"*64,True)
        elif q.startswith("WITH candidates AS"):
            payload={"job_id":"33333333-3333-4333-8333-333333333333"}
            self.all=[("outbox-id","33333333-3333-4333-8333-333333333333",payload,1)]
        elif q.startswith("UPDATE axis_sandbox_jobs SET execution_id"):
            self.rowcount=1
        elif q.startswith("UPDATE axis_sandbox_dispatch_outbox SET status"):
            self.rowcount=1
        else: raise AssertionError("Unexpected SQL: "+q[:100])
    def fetchone(self): return self.one
    def fetchall(self): return self.all
    def close(self): pass

class Connection:
    def __init__(self): self.jobs={}; self.outbox=[]
    def cursor(self): return Cursor(self)

class Transaction:
    def __init__(self, conn): self.conn=conn
    def __enter__(self): return self.conn
    def __exit__(self,*args): return False

class ExecutionControllerTests(unittest.TestCase):
    def setUp(self):
        self.conn=Connection(); self.events=[]
        self.store=PostgresExecutionControllerStore(
            transaction_for_tenant=lambda tenant: Transaction(self.conn),
            audit_append=lambda conn,tenant,actor,event:self.events.append(event))
    def reserve(self, key="request-0001"):
        return self.store.reserve_and_enqueue(tenant_id=TENANT,actor_id=ACTOR,
            idempotency_key=key,skill_id="axis.test",skill_version="1.0.0",
            input_payload=INPUT,input_sha256=INPUT_SHA,package_sha256=PACKAGE_SHA,
            execution_spec={"timeout_seconds":20,"network":False})
    def test_reservation_and_outbox_are_written(self):
        result=self.reserve()
        self.assertTrue(result["created"])
        self.assertEqual(len(self.conn.outbox),1)
        self.assertEqual(self.events[0]["event_type"],"sandbox.execution.reserved")
    def test_same_idempotency_binding_does_not_enqueue_twice(self):
        self.reserve(); again=self.reserve()
        self.assertFalse(again["created"])
        self.assertEqual(len(self.conn.outbox),1)
    def test_changed_actor_binding_is_rejected(self):
        self.reserve()
        with self.assertRaises(ExecutionControllerStoreError):
            self.store.reserve_and_enqueue(tenant_id=TENANT,
                actor_id="44444444-4444-4444-8444-444444444444",
                idempotency_key="request-0001",skill_id="axis.test",
                skill_version="1.0.0",input_payload=INPUT,input_sha256=INPUT_SHA,
                package_sha256=PACKAGE_SHA,execution_spec={"timeout_seconds":20})
    def test_changed_execution_spec_binding_is_rejected(self):
        self.reserve()
        with self.assertRaises(ExecutionControllerStoreError):
            self.store.reserve_and_enqueue(tenant_id=TENANT,actor_id=ACTOR,
                idempotency_key="request-0001",skill_id="axis.test",
                skill_version="1.0.0",input_payload=INPUT,input_sha256=INPUT_SHA,
                package_sha256=PACKAGE_SHA,execution_spec={"timeout_seconds":30,"network":False})
    def test_claim_dispatch_returns_leased_event(self):
        self.reserve()
        events=self.store.claim_dispatch(tenant_id=TENANT,limit=5,lease_seconds=90)
        self.assertEqual(len(events),1)
        self.assertEqual(events[0]["job_id"],"33333333-3333-4333-8333-333333333333")
    def test_backend_acceptance_is_audited(self):
        result=self.reserve()
        self.store.record_backend_acceptance(tenant_id=TENANT,actor_id=ACTOR,
            job_id=result["job_id"],backend_execution_id="docker-job-123",
            execution_spec_sha256=result["execution_spec_sha256"])
        self.assertEqual(self.events[-1]["event_type"],"sandbox.backend.accepted")
    def test_terminal_backend_result_is_persisted_with_digest(self):
        result=self.reserve()
        self.store.record_backend_acceptance(tenant_id=TENANT,actor_id=ACTOR,
            job_id=result["job_id"],backend_execution_id="docker-exec",
            execution_spec_sha256=result["execution_spec_sha256"])
        self.store.record_backend_result(tenant_id=TENANT,actor_id=ACTOR,
            job_id=result["job_id"],backend_execution_id="docker-exec",
            execution_spec_sha256=result["execution_spec_sha256"],
            status="succeeded",output={"answer":42},cleanup_confirmed=True)
        sql=[q for q,_ in self.conn.calls if q.startswith("UPDATE axis_sandbox_backend_executions")]
        self.assertTrue(sql)
        self.assertEqual(self.events[-1]["event_type"],"sandbox.backend.result_recorded")
    def test_terminal_result_requires_cleanup_confirmation(self):
        result=self.reserve()
        self.store.record_backend_acceptance(tenant_id=TENANT,actor_id=ACTOR,
            job_id=result["job_id"],backend_execution_id="docker-exec",
            execution_spec_sha256=result["execution_spec_sha256"])
        with self.assertRaises(ExecutionControllerStoreError):
            self.store.record_backend_result(tenant_id=TENANT,actor_id=ACTOR,
                job_id=result["job_id"],backend_execution_id="docker-exec",
                execution_spec_sha256=result["execution_spec_sha256"],
                status="succeeded",output={"answer":42},cleanup_confirmed=False)
    def test_bad_input_digest_is_rejected(self):
        with self.assertRaises(ExecutionControllerStoreError):
            self.store.reserve_and_enqueue(tenant_id=TENANT,actor_id=ACTOR,
                idempotency_key="request-0002",skill_id="axis.test",skill_version="1",
                input_payload=INPUT,input_sha256="b"*64,package_sha256=PACKAGE_SHA,
                execution_spec={})
    def test_invalid_limits_are_rejected(self):
        with self.assertRaises(ExecutionControllerStoreError):
            self.store.claim_dispatch(tenant_id=TENANT,limit=0)
        with self.assertRaises(ExecutionControllerStoreError):
            self.store.claim_dispatch(tenant_id=TENANT,lease_seconds=True)

if __name__=="__main__": unittest.main()
