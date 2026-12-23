import sys, unittest, uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"finance"/"src"))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"finance_ops"/"src"))
from postgres_repository import PostgresFinanceRepository, RepositoryError
from finance import Journal, JournalLine, ReconciliationResult, ReconciliationItem
from finance_ops import FinanceOpsState

TENANT=str(uuid.uuid4())
class Cursor:
 def __init__(self,conn): self.conn=conn; self.result=None; self.rows=[]
 def execute(self,sql,args):
  self.conn.calls.append((sql,args))
  if "INSERT INTO axis_finance_journals" in sql: self.result=("j1",)
  elif "INSERT INTO axis_finance_reconciliations" in sql: self.result=("r1",)
  elif "INSERT INTO axis_finance_ops_payout_state" in sql: self.result=(1,)
  elif "SELECT payload_sha256 FROM axis_finance_journals" in sql: self.result=("a"*64,)
  elif "SELECT payload_sha256 FROM axis_finance_reconciliations" in sql: self.result=("b"*64,)
  else: self.result=None
 def fetchone(self): v=self.result; self.result=None; return v
 def fetchall(self): return self.rows
 def close(self): pass
class Conn:
 def __init__(self): self.calls=[]; self.committed=False; self.rolled=False
 def cursor(self): return Cursor(self)
 def commit(self): self.committed=True
 def rollback(self): self.rolled=True
 def close(self): pass
class Transaction:
 def __init__(self,conn): self.conn=conn
 def __enter__(self): return self.conn
 def __exit__(self,t,v,b):
  if t: self.conn.rollback()
  else: self.conn.commit()
  self.conn.close()
  return False
class RepositoryTests(unittest.TestCase):
 def setUp(self):
  self.conn=Conn(); self.audits=[]
  self.repo=PostgresFinanceRepository(transaction_for_tenant=lambda t:Transaction(self.conn),
   audit_append=lambda c,t,a,e:self.audits.append((c,t,a,e)),
   actor_for_audit=lambda t,e:str(uuid.uuid4()))
 def test_journal_bundle_is_tenant_scoped_atomic_and_audited(self):
  j=Journal(TENANT,"j1","capture","src",(JournalLine("cash","debit",100,"USD"),JournalLine("revenue","credit",100,"USD")),"a"*64)
  self.assertTrue(self.repo.commit_journal_bundle(j,{"event":"finance.journal.posted"}))
  self.assertTrue(self.conn.committed); self.assertEqual(len(self.audits),1)
  self.assertTrue(all(TENANT in args for sql,args in self.conn.calls if "tenant_id=%s" in sql or "VALUES" in sql))
  self.assertEqual(sum("INSERT INTO axis_finance_journal_lines" in sql for sql,args in self.conn.calls),2)
 def test_reconciliation_bundle_inserts_items_and_audit(self):
  r=ReconciliationResult(TENANT,"r1","provider",(ReconciliationItem("ref","tx","USD",100,100,"matched",0),),1,0,"b"*64)
  self.assertTrue(self.repo.commit_reconciliation_bundle(r,{"event":"finance.reconciliation.completed"}))
  self.assertTrue(self.conn.committed); self.assertEqual(len(self.audits),1)
  self.assertTrue(any("axis_finance_reconciliation_items" in sql for sql,args in self.conn.calls))
 def test_payout_state_uses_optimistic_version_and_atomic_audit(self):
  s=FinanceOpsState(TENANT,"p1",None,None,None,False,"actor-a","actor-b",False,None,1)
  self.assertTrue(self.repo.commit_payout_state_bundle(s,{"event":"finance.payout.approved"}))
  sql=[x[0] for x in self.conn.calls if "INSERT INTO axis_finance_ops_payout_state" in x[0]][0]
  self.assertIn("state_version=EXCLUDED.state_version-1",sql)
  self.assertTrue(self.conn.committed); self.assertEqual(len(self.audits),1)
 def test_tenant_must_be_uuid_before_database_access(self):
  with self.assertRaises(RepositoryError): self.repo.payout_get("tenant-not-uuid","p1")
  self.assertEqual(self.conn.calls,[])
 def test_audit_failure_rolls_back_journal(self):
  self.repo.audit_append=lambda *a: (_ for _ in ()).throw(RuntimeError("audit down"))
  j=Journal(TENANT,"j1","capture","src",(JournalLine("cash","debit",100,"USD"),JournalLine("revenue","credit",100,"USD")),"a"*64)
  with self.assertRaises(RuntimeError): self.repo.commit_journal_bundle(j,{"event":"finance.journal.posted"})
  self.assertTrue(self.conn.rolled); self.assertFalse(self.conn.committed)
if __name__=="__main__": unittest.main()
