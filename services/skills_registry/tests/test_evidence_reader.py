import sys,unittest
from pathlib import Path
from contextlib import nullcontext
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/skills_registry/src"))
from evidence_reader import PostgresEvidenceReader,EvidenceReaderError
TENANT="123e4567-e89b-42d3-a456-426614174000"
class Cursor:
 def execute(self,sql,args):self.args=args
 def fetchall(self):return [("evidence-id","actor-id",None,"exec-1","skill.execution.completed",{"asset_ref":"A1"},"a"*64,"2026-12-24T00:00:00Z")]
 def close(self):pass
class Conn:
 def cursor(self):return Cursor()
class EvidenceReaderTests(unittest.TestCase):
 def setUp(self):self.reader=PostgresEvidenceReader(transaction_factory=lambda **kw:nullcontext(Conn()))
 def test_lists_tenant_execution_evidence(self):
  rows=self.reader.list_evidence(tenant_id=TENANT,limit=10)
  self.assertEqual(rows[0]["event_type"],"skill.execution.completed")
  self.assertEqual(rows[0]["payload"]["asset_ref"],"A1")
 def test_rejects_invalid_tenant_and_pagination(self):
  with self.assertRaises(EvidenceReaderError):self.reader.list_evidence(tenant_id="bad")
  with self.assertRaises(EvidenceReaderError):self.reader.list_evidence(tenant_id=TENANT,limit=101)
if __name__=="__main__":unittest.main()
