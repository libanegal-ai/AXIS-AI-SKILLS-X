-- AXIS Marketplace persistence contract. Requires review and controlled test deployment.
BEGIN;
CREATE TABLE IF NOT EXISTS axis_marketplace_listings (
 listing_id TEXT PRIMARY KEY,
 skill_id TEXT NOT NULL,
 skill_version TEXT NOT NULL,
 publisher_id TEXT NOT NULL,
 title TEXT NOT NULL CHECK (length(title) BETWEEN 1 AND 160),
 pricing_model TEXT NOT NULL CHECK (pricing_model IN ('per_call','subscription','one_time','enterprise_quote')),
 currency CHAR(3) NOT NULL CHECK (currency ~ '^[A-Z]{3}$'),
 unit_amount_minor BIGINT NOT NULL CHECK (unit_amount_minor>=0),
 status TEXT NOT NULL CHECK (status IN ('active','paused','withdrawn')),
 skill_content_sha256 CHAR(64) NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(skill_id,skill_version,listing_id)
);
CREATE INDEX IF NOT EXISTS axis_marketplace_active_idx ON axis_marketplace_listings(status,pricing_model,currency);
CREATE TABLE IF NOT EXISTS axis_marketplace_usage (
 tenant_id UUID NOT NULL,
 event_id TEXT NOT NULL,
 actor_id TEXT NOT NULL,
 listing_id TEXT NOT NULL REFERENCES axis_marketplace_listings(listing_id) ON DELETE RESTRICT,
 units BIGINT NOT NULL CHECK (units>0),
 gross_minor BIGINT NOT NULL CHECK (gross_minor>=0),
 tax_minor BIGINT NOT NULL CHECK (tax_minor>=0),
 processor_fee_minor BIGINT NOT NULL CHECK (processor_fee_minor>=0),
 currency CHAR(3) NOT NULL,
 payload_sha256 CHAR(64) NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,event_id),
 CHECK(tax_minor+processor_fee_minor<=gross_minor)
);
CREATE TABLE IF NOT EXISTS axis_marketplace_ledger (
 id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 tenant_id UUID NOT NULL,
 event_id TEXT NOT NULL,
 allocation_type TEXT NOT NULL CHECK (allocation_type IN ('gross','tax','processor_fee','publisher_share','platform_share','refund','chargeback')),
 account_ref TEXT NOT NULL,
 amount_minor BIGINT NOT NULL,
 currency CHAR(3) NOT NULL,
 reversal_of BIGINT REFERENCES axis_marketplace_ledger(id) ON DELETE RESTRICT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(tenant_id,event_id,allocation_type,account_ref)
);
CREATE TABLE IF NOT EXISTS axis_marketplace_entitlements (
 tenant_id UUID NOT NULL,
 actor_id UUID NOT NULL,
 skill_id TEXT NOT NULL,
 skill_version TEXT NOT NULL,
 entitlement_type TEXT NOT NULL CHECK(entitlement_type IN ('subscription','one_time','enterprise','trial')),
 status TEXT NOT NULL CHECK(status IN ('active','past_due','cancelled','expired','revoked')),
 valid_from TIMESTAMPTZ NOT NULL,
 valid_until TIMESTAMPTZ,
 provider_reference TEXT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,actor_id,skill_id,skill_version,entitlement_type)
);
CREATE OR REPLACE FUNCTION axis_marketplace_ledger_immutable()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'Marketplace ledger is append-only; use reversal entries'; END $$;
DROP TRIGGER IF EXISTS axis_marketplace_ledger_no_change ON axis_marketplace_ledger;
CREATE TRIGGER axis_marketplace_ledger_no_change BEFORE UPDATE OR DELETE ON axis_marketplace_ledger
 FOR EACH ROW EXECUTE FUNCTION axis_marketplace_ledger_immutable();
ALTER TABLE axis_marketplace_listings ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_marketplace_listings FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_marketplace_usage ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_marketplace_usage FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_marketplace_ledger ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_marketplace_ledger FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_marketplace_entitlements ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_marketplace_entitlements FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_marketplace_usage_tenant ON axis_marketplace_usage;
CREATE POLICY axis_marketplace_usage_tenant ON axis_marketplace_usage
 USING (tenant_id=axis_current_tenant_id()) WITH CHECK (tenant_id=axis_current_tenant_id());
DROP POLICY IF EXISTS axis_marketplace_ledger_tenant ON axis_marketplace_ledger;
CREATE POLICY axis_marketplace_ledger_tenant ON axis_marketplace_ledger
 USING (tenant_id=axis_current_tenant_id()) WITH CHECK (tenant_id=axis_current_tenant_id());
DROP POLICY IF EXISTS axis_marketplace_entitlement_tenant ON axis_marketplace_entitlements;
CREATE POLICY axis_marketplace_entitlement_tenant ON axis_marketplace_entitlements
 USING (tenant_id=axis_current_tenant_id()) WITH CHECK (tenant_id=axis_current_tenant_id());
DROP POLICY IF EXISTS axis_marketplace_listing_read ON axis_marketplace_listings;
CREATE POLICY axis_marketplace_listing_read ON axis_marketplace_listings
 USING (status='active');
REVOKE ALL ON axis_marketplace_listings,axis_marketplace_usage,axis_marketplace_ledger,axis_marketplace_entitlements FROM PUBLIC;
COMMIT;
