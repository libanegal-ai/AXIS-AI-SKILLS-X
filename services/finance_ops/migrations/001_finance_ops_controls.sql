-- AXIS Finance Operations control-state schema proposal.
BEGIN;
CREATE TABLE IF NOT EXISTS axis_finance_ops_payout_state (
 tenant_id UUID NOT NULL,
 payout_id TEXT NOT NULL,
 reconciliation_id TEXT,
 settlement_reference TEXT,
 settlement_evidence_sha256 CHAR(64),
 settlement_confirmed BOOLEAN NOT NULL DEFAULT FALSE,
 approved_by TEXT,
 release_authorized_by TEXT,
 payout_paid BOOLEAN NOT NULL DEFAULT FALSE,
 payout_evidence_sha256 CHAR(64),
 state_version BIGINT NOT NULL DEFAULT 0 CHECK(state_version>=0),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,payout_id),
 CHECK (approved_by IS NULL OR approved_by <> release_authorized_by),
 CHECK (settlement_evidence_sha256 IS NULL OR settlement_evidence_sha256 ~ '^[0-9a-f]{64}$'),
 CHECK (payout_evidence_sha256 IS NULL OR payout_evidence_sha256 ~ '^[0-9a-f]{64}$'),
 CHECK (payout_paid = (payout_evidence_sha256 IS NOT NULL))
);
CREATE TABLE IF NOT EXISTS axis_finance_ops_evidence (
 tenant_id UUID NOT NULL,
 evidence_id TEXT NOT NULL,
 payout_id TEXT NOT NULL,
 evidence_kind TEXT NOT NULL CHECK(evidence_kind IN ('provider_settlement','provider_payout')),
 provider TEXT NOT NULL,
 provider_reference TEXT NOT NULL,
 amount_minor BIGINT NOT NULL CHECK(amount_minor>0),
 currency CHAR(3) NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 evidence_sha256 CHAR(64) NOT NULL CHECK(evidence_sha256 ~ '^[0-9a-f]{64}$'),
 verified_at TIMESTAMPTZ NOT NULL,
 PRIMARY KEY(tenant_id,evidence_id),
 FOREIGN KEY(tenant_id,payout_id) REFERENCES axis_finance_ops_payout_state(tenant_id,payout_id) ON DELETE RESTRICT
);
CREATE OR REPLACE FUNCTION axis_finance_ops_reject_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'AXIS finance operation evidence is append-only'; END $$;
DROP TRIGGER IF EXISTS axis_finance_ops_evidence_immutable ON axis_finance_ops_evidence;
CREATE TRIGGER axis_finance_ops_evidence_immutable BEFORE UPDATE OR DELETE ON axis_finance_ops_evidence FOR EACH ROW EXECUTE FUNCTION axis_finance_ops_reject_mutation();
ALTER TABLE axis_finance_ops_payout_state ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_ops_payout_state FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_ops_evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_ops_evidence FORCE ROW LEVEL SECURITY;
CREATE POLICY axis_finance_ops_state_tenant_scope ON axis_finance_ops_payout_state USING (tenant_id=axis_current_tenant_id()) WITH CHECK (tenant_id=axis_current_tenant_id());
CREATE POLICY axis_finance_ops_evidence_tenant_scope ON axis_finance_ops_evidence USING (tenant_id=axis_current_tenant_id()) WITH CHECK (tenant_id=axis_current_tenant_id());
REVOKE ALL ON axis_finance_ops_payout_state,axis_finance_ops_evidence FROM PUBLIC;
COMMIT;
