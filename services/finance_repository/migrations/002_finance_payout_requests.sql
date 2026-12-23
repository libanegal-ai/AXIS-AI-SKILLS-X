-- AXIS finance repository payout request persistence extension.
-- PostgreSQL 15+. Apply after finance_ops migration 001 and identity RLS helpers.
BEGIN;
CREATE TABLE IF NOT EXISTS axis_finance_payout_requests (
 tenant_id UUID NOT NULL,
 payout_id TEXT NOT NULL,
 publisher_id TEXT NOT NULL,
 amount_minor BIGINT NOT NULL CHECK(amount_minor>0),
 currency CHAR(3) NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 status TEXT NOT NULL CHECK(status IN ('requested','approved','release_authorized','submitted','paid','failed','cancelled')),
 requested_by TEXT NOT NULL,
 requested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,payout_id)
);
CREATE INDEX IF NOT EXISTS axis_finance_payout_publisher_idx
 ON axis_finance_payout_requests(tenant_id,publisher_id,currency,status);
ALTER TABLE axis_finance_payout_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_finance_payout_requests FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_finance_payout_requests_tenant_scope ON axis_finance_payout_requests;
CREATE POLICY axis_finance_payout_requests_tenant_scope ON axis_finance_payout_requests
 USING (tenant_id=axis_current_tenant_id()) WITH CHECK (tenant_id=axis_current_tenant_id());
REVOKE ALL ON axis_finance_payout_requests FROM PUBLIC;
COMMIT;
