-- AXIS Financial Accounting and Reconciliation schema contract.
-- PostgreSQL 15+. Review with marketplace/payment schemas before controlled deployment.
BEGIN;
CREATE TABLE IF NOT EXISTS axis_finance_journals (
 tenant_id UUID NOT NULL,
 journal_id TEXT NOT NULL CHECK (journal_id ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
 source_type TEXT NOT NULL,
 source_id TEXT NOT NULL,
 payload_sha256 CHAR(64) NOT NULL CHECK (payload_sha256 ~ '^[0-9a-f]{64}$'),
 posted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,journal_id),
 UNIQUE(tenant_id,source_type,source_id,journal_id)
);
CREATE TABLE IF NOT EXISTS axis_finance_journal_lines (
 id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 tenant_id UUID NOT NULL,
 journal_id TEXT NOT NULL,
 line_no INTEGER NOT NULL CHECK(line_no>0),
 account_code TEXT NOT NULL,
 direction TEXT NOT NULL CHECK(direction IN ('debit','credit')),
 amount_minor BIGINT NOT NULL CHECK(amount_minor>0),
 currency CHAR(3) NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 memo TEXT NOT NULL DEFAULT '',
 FOREIGN KEY(tenant_id,journal_id) REFERENCES axis_finance_journals(tenant_id,journal_id) ON DELETE RESTRICT,
 UNIQUE(tenant_id,journal_id,line_no)
);
CREATE TABLE IF NOT EXISTS axis_finance_reconciliations (
 tenant_id UUID NOT NULL,
 reconciliation_id TEXT NOT NULL,
 provider TEXT NOT NULL,
 payload_sha256 CHAR(64) NOT NULL CHECK(payload_sha256 ~ '^[0-9a-f]{64}$'),
 matched_count INTEGER NOT NULL CHECK(matched_count>=0),
 exception_count INTEGER NOT NULL CHECK(exception_count>=0),
 completed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,reconciliation_id)
);
CREATE TABLE IF NOT EXISTS axis_finance_reconciliation_items (
 tenant_id UUID NOT NULL,
 reconciliation_id TEXT NOT NULL,
 item_no INTEGER NOT NULL CHECK(item_no>0),
 provider_transaction_ref TEXT NOT NULL,
 transaction_id TEXT NOT NULL,
 currency CHAR(3) NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 provider_amount_minor BIGINT,
 ledger_amount_minor BIGINT,
 status TEXT NOT NULL CHECK(status IN ('matched','amount_mismatch','reference_mismatch','provider_only','ledger_only')),
 variance_minor BIGINT NOT NULL,
 PRIMARY KEY(tenant_id,reconciliation_id,item_no),
 FOREIGN KEY(tenant_id,reconciliation_id) REFERENCES axis_finance_reconciliations(tenant_id,reconciliation_id) ON DELETE RESTRICT
);
CREATE INDEX IF NOT EXISTS axis_finance_reconciliation_status_idx ON axis_finance_reconciliation_items(tenant_id,status);
CREATE OR REPLACE FUNCTION axis_finance_reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'AXIS financial records are append-only; post reversal entries'; END $$;
DROP TRIGGER IF EXISTS axis_finance_journals_immutable ON axis_finance_journals;
CREATE TRIGGER axis_finance_journals_immutable BEFORE UPDATE OR DELETE ON axis_finance_journals FOR EACH ROW EXECUTE FUNCTION axis_finance_reject_mutation();
DROP TRIGGER IF EXISTS axis_finance_lines_immutable ON axis_finance_journal_lines;
CREATE TRIGGER axis_finance_lines_immutable BEFORE UPDATE OR DELETE ON axis_finance_journal_lines FOR EACH ROW EXECUTE FUNCTION axis_finance_reject_mutation();
DROP TRIGGER IF EXISTS axis_finance_recons_immutable ON axis_finance_reconciliations;
CREATE TRIGGER axis_finance_recons_immutable BEFORE UPDATE OR DELETE ON axis_finance_reconciliations FOR EACH ROW EXECUTE FUNCTION axis_finance_reject_mutation();
DROP TRIGGER IF EXISTS axis_finance_recon_items_immutable ON axis_finance_reconciliation_items;
CREATE TRIGGER axis_finance_recon_items_immutable BEFORE UPDATE OR DELETE ON axis_finance_reconciliation_items FOR EACH ROW EXECUTE FUNCTION axis_finance_reject_mutation();
ALTER TABLE axis_finance_journals ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_journals FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_journal_lines ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_journal_lines FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_reconciliations ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_reconciliations FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_reconciliation_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_reconciliation_items FORCE ROW LEVEL SECURITY;
DO $$
DECLARE t TEXT;
BEGIN
 FOREACH t IN ARRAY ARRAY['axis_finance_journals','axis_finance_journal_lines','axis_finance_reconciliations','axis_finance_reconciliation_items'] LOOP
  EXECUTE format('DROP POLICY IF EXISTS %I ON %I',t||'_tenant_scope',t);
  EXECUTE format('CREATE POLICY %I ON %I USING (tenant_id=axis_current_tenant_id()) WITH CHECK (tenant_id=axis_current_tenant_id())',t||'_tenant_scope',t);
 END LOOP;
END $$;
REVOKE ALL ON axis_finance_journals,axis_finance_journal_lines,axis_finance_reconciliations,axis_finance_reconciliation_items FROM PUBLIC;
COMMIT;
