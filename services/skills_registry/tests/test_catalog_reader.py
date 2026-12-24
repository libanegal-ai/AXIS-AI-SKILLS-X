import sys,unittest,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services/skills_registry/src"))
from catalog_reader import PostgresSkillCatalogReader,SkillCatalogError
TENANT="123e4567-e89b-42d3-a456-426614174000"
class Cursor:
 def execute(self,sql,args):self.args=args
 def fetchall(self):return [("axis.demo","0.1.0","1.0",{"skill_id":"axis.demo"},"a"*64,"b"*64,"c"*40,"draft","2026-12-24T00:00:00Z")]
 def close(self):pass
class Connection:
 def cursor(self):return Cursor()
class ReaderTests(unittest.TestCase):
 def setUp(self):self.reader=PostgresSkillCatalogReader(transaction_factory=lambda **kw:__import__("contextlib").nullcontext(Connection()))
 def test_lists_tenant_scoped_skill_metadata(self):
  rows=self.reader.list_versions(tenant_id=TENANT,limit=25)
  self.assertEqual(rows[0]["skill_id"],"axis.demo");self.assertEqual(rows[0]["lifecycle_status"],"draft")
 def test_rejects_invalid_tenant_and_pagination(self):
  with self.assertRaises(SkillCatalogError):self.reader.list_versions(tenant_id="not-a-uuid")
  with self.assertRaises(SkillCatalogError):self.reader.list_versions(tenant_id=TENANT,limit=1000)
 def test_rejects_unapproved_lifecycle_filter(self):
  with self.assertRaises(SkillCatalogError):self.reader.list_versions(tenant_id=TENANT,lifecycle_status="published")
if __name__=="__main__":unittest.main()
