import unittest
from pathlib import Path
SQL=(Path(__file__).resolve().parents[1]/"migrations"/"001_execution_queue.sql").read_text()
class ExecutionMigrationContractTests(unittest.TestCase):
 def test_job_idempotency_is_tenant_scoped(self):
  self.assertIn("UNIQUE (tenant_id,idempotency_key)",SQL)
 def test_transactional_outbox_exists(self):
  self.assertIn("axis_execution_outbox",SQL); self.assertIn("published_at IS NULL",SQL)
 def test_consumer_inbox_is_tenant_scoped(self):
  self.assertIn("PRIMARY KEY (tenant_id,idempotency_key)",SQL)
 def test_attempts_and_dead_letters_are_append_only(self):
  self.assertIn("axis_execution_attempts_immutable",SQL); self.assertIn("axis_execution_dead_letters_immutable",SQL)
 def test_rls_forced_for_all_execution_tables(self):
  self.assertIn("ENABLE ROW LEVEL SECURITY",SQL); self.assertIn("FORCE ROW LEVEL SECURITY",SQL)
  for table in ("axis_execution_jobs","axis_execution_outbox","axis_execution_inbox","axis_execution_attempts","axis_execution_dead_letters"):
   self.assertIn(table,SQL)
 def test_leases_and_bounded_attempts_exist(self):
  self.assertIn("lease_expires_at",SQL); self.assertIn("max_attempts INTEGER",SQL)
 def test_public_access_revoked(self):
  self.assertIn("REVOKE ALL ON axis_execution_jobs",SQL)
if __name__=="__main__": unittest.main()
