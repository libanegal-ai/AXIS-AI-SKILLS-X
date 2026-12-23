from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[3]
SQL=(ROOT/"services"/"identity"/"migrations"/"002_rls_and_durable_audit.sql").read_text(encoding="utf-8")
class RlsMigrationContractTests(unittest.TestCase):
 def test_external_oidc_subject_maps_to_local_account(self):
  self.assertIn("CREATE TABLE IF NOT EXISTS axis_external_identities",SQL)
  self.assertIn("UNIQUE (issuer, subject)",SQL)
 def test_account_reads_are_tenant_scoped(self):
  self.assertIn("CREATE POLICY axis_accounts_tenant_read",SQL)
  self.assertIn("axis_current_actor_id()",SQL)
 def test_transaction_local_tenant_and_actor_context(self):
  self.assertIn("current_setting('axis.tenant_id', true)",SQL); self.assertIn("current_setting('axis.actor_id', true)",SQL)
 def test_membership_rls_enabled_and_forced(self):
  self.assertIn("ALTER TABLE axis_tenant_memberships ENABLE ROW LEVEL SECURITY",SQL); self.assertIn("ALTER TABLE axis_tenant_memberships FORCE ROW LEVEL SECURITY",SQL)
 def test_tenant_audit_rls_enabled_and_forced(self):
  self.assertIn("ALTER TABLE axis_tenant_audit_events FORCE ROW LEVEL SECURITY",SQL)
 def test_audit_events_are_append_only(self):
  self.assertIn("BEFORE UPDATE OR DELETE ON axis_tenant_audit_events",SQL); self.assertIn("BEFORE UPDATE OR DELETE ON axis_identity_audit_events",SQL)
 def test_hash_chain_head_is_locked(self):
  self.assertIn("FOR UPDATE",SQL); self.assertIn("last_sequence=NEW.sequence",SQL)
 def test_audit_tenant_actor_match_context(self):
  self.assertIn("audit tenant does not match transaction tenant context",SQL); self.assertIn("audit actor does not match transaction actor context",SQL)
 def test_global_password_reset_tables_not_force_rls(self):
  self.assertNotIn("ALTER TABLE axis_sessions FORCE ROW LEVEL SECURITY",SQL)
  self.assertNotIn("ALTER TABLE axis_password_reset_events FORCE ROW LEVEL SECURITY",SQL)
if __name__=="__main__": unittest.main()
