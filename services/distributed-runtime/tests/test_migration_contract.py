import unittest
from pathlib import Path
MIG=Path(__file__).resolve().parents[1]/"migrations"
SQL=(MIG/"001_execution_queue.sql").read_text()
LIVE=(MIG/"002_postgres-live-adapter.sql").read_text()
CONTEXT=(Path(__file__).resolve().parents[3]/"services"/"identity"/"migrations"/"003_signed_tenant_context.sql").read_text()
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
 def test_live_adapter_adds_signed_envelope_columns(self):
  for field in ("message_id","issued_at","expires_at","signature","envelope_json"):
   self.assertIn(field,LIVE)
 def test_outbox_has_claim_lease_and_retry_schedule(self):
  self.assertIn("lease_expires_at",LIVE); self.assertIn("next_attempt_at",LIVE)
 def test_tenant_consistent_composite_foreign_keys(self):
  self.assertIn("axis_execution_outbox_tenant_job_fk",LIVE)
  self.assertIn("axis_execution_attempts_tenant_job_fk",LIVE)
  self.assertIn("axis_execution_dead_letters_tenant_job_fk",LIVE)
 def test_retry_attempt_evidence_has_outcome_uniqueness(self):
  self.assertIn("axis_execution_attempts_tenant_job_attempt_outcome_uq",LIVE)
 def test_signed_context_key_registry_is_not_public(self):
  self.assertIn("axis_context_signing_keys",CONTEXT)
  self.assertIn("REVOKE ALL ON axis_context_signing_keys FROM PUBLIC",CONTEXT)
 def test_unsigned_context_fails_closed(self):
  self.assertIn("axis_context_is_valid()",CONTEXT)
  self.assertIn("RETURN FALSE",CONTEXT)
  self.assertIn("IF NOT axis_context_is_valid() THEN RETURN NULL",CONTEXT)
 def test_rls_context_signature_uses_hmac(self):
  self.assertIn("hmac(convert_to(v_material,'UTF8'),v_secret,'sha256')",CONTEXT)
  self.assertIn("axis.context_signature",CONTEXT)
if __name__=="__main__": unittest.main()
