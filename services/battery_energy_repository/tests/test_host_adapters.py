import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"battery_energy_repository"/"src"))
from host_adapters import PooledPostgresTransactionFactory, PostgresBatteryAuditWriter, PostgresExecutionAuditAppender, PostgresEvidenceAuthorizer

class Cursor:
    def __init__(self, result=None): self.calls=[]; self.result=result
    def execute(self,sql,args): self.calls.append((sql,args))
    def fetchone(self): return self.result
    def close(self): pass

class Transaction:
    def __init__(self, connection): self.connection=connection
    def __enter__(self): self.connection.started=True; return self
    def __exit__(self,*args): self.connection.finished=True; return False

class Connection:
    def __init__(self, result=None): self.started=False; self.finished=False; self.cur=Cursor(result)
    def transaction(self): return Transaction(self)
    def cursor(self): return self.cur

class ConnectionContext:
    def __init__(self, connection): self.connection=connection
    def __enter__(self): return self.connection
    def __exit__(self,*args): return False

class Pool:
    def __init__(self, connection): self.conn=connection
    def connection(self): return ConnectionContext(self.conn)

class HostAdapterTests(unittest.TestCase):
    def test_pool_adapter_opens_and_closes_transaction_scope(self):
        conn=Connection()
        factory=PooledPostgresTransactionFactory(Pool(conn))
        with factory(tenant_id="tenant-a") as actual:
            self.assertIs(actual,conn)
            self.assertTrue(conn.started)
        self.assertTrue(conn.finished)

    def test_audit_writer_uses_supplied_transaction(self):
        conn=Connection()
        writer=PostgresBatteryAuditWriter()
        writer(conn,"tenant-a","actor-a",{"event_type":"battery.test","request_id":"req-1"})
        sql,args=conn.cur.calls[0]
        self.assertIn("axis_battery_audit_events",sql)
        self.assertEqual(args[0],"tenant-a")
        self.assertEqual(args[2],"actor-a")
        self.assertEqual(args[3],"req-1")

    def test_execution_audit_uses_tenant_and_actor_context(self):
        calls=[]
        class Tx:
            def __init__(self,tenant,actor): self.tenant=tenant; self.actor=actor
            def __enter__(self): return object()
            def __exit__(self,*args): return False
        def tx(*,tenant_id,actor_id): calls.append((tenant_id,actor_id)); return Tx(tenant_id,actor_id)
        writer=lambda conn,tenant,actor,event: calls.append((tenant,actor,event["event_type"]))
        appender=PostgresExecutionAuditAppender(transaction_for_tenant=tx,audit_writer=writer)
        appender({"tenant_id":"tenant-a","actor_id":"actor-a","event_type":"skill.started"})
        self.assertEqual(calls,[("tenant-a","actor-a"),("tenant-a","actor-a","skill.started")])

    def test_evidence_authorizer_is_tenant_scoped(self):
        conn=Connection(result=(1,))
        class Tx:
            def __enter__(self): return conn
            def __exit__(self,*args): return False
        calls=[]
        def tx(*,tenant_id,actor_id): calls.append((tenant_id,actor_id)); return Tx()
        allowed=PostgresEvidenceAuthorizer(transaction_for_tenant=tx)
        self.assertTrue(allowed("tenant-a","actor-a","ev-1"))
        self.assertEqual(calls,[("tenant-a","actor-a")])
        self.assertIn("tenant_id=%s",conn.cur.calls[0][0])

if __name__=="__main__":
    unittest.main()
