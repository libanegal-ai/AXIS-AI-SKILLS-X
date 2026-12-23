import unittest
from postgres_job_store import PostgresSandboxJobStore, SandboxJobStoreError

class Cursor:
    def __init__(self, conn): self.conn=conn; self.row=None; self.rows=[]
    def execute(self, sql, params=()):
        self.conn.calls.append((sql,params))
        if "INSERT INTO axis_sandbox_jobs" in sql:
            self.row=("job-1",) if self.conn.inserted is False else None
            self.conn.inserted=True
        elif "UPDATE axis_sandbox_jobs SET status=%s,result_json" in sql:
            self.row=("job-1","actor-1") if self.conn.update_row else None
        elif "SELECT status,result_json" in sql:
            self.row=("succeeded",'{"status":"succeeded"}')
        elif "SELECT job_id::text" in sql:
            self.row=None
        elif "WITH candidates AS" in sql:
            self.rows=[("job-1","req-00001","axis.demo.skill","0.1.0","a"*64,"b"*64,None,1)]
    def fetchone(self): return self.row
    def fetchall(self): return self.rows
    def close(self): pass
class Conn:
    def __init__(self): self.calls=[]; self.inserted=False; self.update_row=True
    def cursor(self): return Cursor(self)
class Tx:
    def __init__(self): self.conn=Conn(); self.tenants=[]
    def __call__(self,tenant):
        self.tenants.append(tenant)
        class Ctx:
            def __enter__(_): return self.conn
            def __exit__(_, *a): return False
        return Ctx()

TENANT="11111111-1111-4111-8111-111111111111"
ACTOR="22222222-2222-4222-8222-222222222222"
class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tx=Tx(); self.events=[]
        self.store=PostgresSandboxJobStore(transaction_for_tenant=self.tx,
            audit_append=lambda conn,t,a,e:self.events.append(e))
    def test_atomic_insert_and_same_transaction_audit(self):
        self.assertTrue(self.store.reserve(tenant_id=TENANT,idempotency_key="request-0001",
            input_sha256="a"*64,package_sha256="b"*64,skill_id="axis.demo.skill",
            skill_version="0.1.0",actor_id=ACTOR))
        self.assertEqual(self.events[0]["event_type"],"sandbox.job.reserved")
        self.assertIn("ON CONFLICT(tenant_id,idempotency_key) DO NOTHING",
            self.tx.conn.calls[0][0])
    def test_duplicate_reservation_returns_false(self):
        self.store.reserve(tenant_id=TENANT,idempotency_key="request-0001",
            input_sha256="a"*64,package_sha256="b"*64,skill_id="axis.demo.skill",
            skill_version="0.1.0")
        self.assertFalse(self.store.reserve(tenant_id=TENANT,idempotency_key="request-0001",
            input_sha256="a"*64,package_sha256="b"*64,skill_id="axis.demo.skill",
            skill_version="0.1.0"))
    def test_complete_is_audited(self):
        self.store.complete(TENANT,"request-0001",result={"status":"succeeded"},status="succeeded")
        self.assertEqual(self.events[0]["event_type"],"sandbox.job.completed")
    def test_reject_invalid_status(self):
        with self.assertRaises(SandboxJobStoreError):
            self.store.complete(TENANT,"request-0001",result={},status="running")
    def test_claim_stale_marks_reconciliation_not_retry(self):
        rows=self.store.claim_stale(tenant_id=TENANT,stale_seconds=120)
        self.assertEqual(rows[0]["job_id"],"job-1")
        sql=self.tx.conn.calls[-1][0]
        self.assertIn("FOR UPDATE SKIP LOCKED",sql)
        self.assertIn("status='reconciliation_required'",sql)
        self.assertNotIn("backend.run",sql)
    def test_tenant_context_is_always_scoped(self):
        self.store.get(TENANT,"request-0001")
        self.assertEqual(self.tx.tenants,[TENANT])
    def test_reject_bad_tenant_and_limits(self):
        with self.assertRaises(SandboxJobStoreError): self.store.get("bad","request-0001")
        with self.assertRaises(SandboxJobStoreError): self.store.claim_stale(tenant_id=TENANT,limit=0)

if __name__=="__main__": unittest.main()
