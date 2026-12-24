-- AXIS cross-domain tenant asset registry. Requires identity migrations 001-003.
BEGIN;
CREATE TABLE IF NOT EXISTS axis_universal_assets (
 tenant_id UUID NOT NULL REFERENCES axis_tenants(id) ON DELETE RESTRICT,
 asset_ref TEXT NOT NULL CHECK (asset_ref ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
 mobility_domain TEXT NOT NULL CHECK (mobility_domain IN
  ('road_automotive','aviation','maritime','railway','heavy_equipment','public_transport','micromobility')),
 asset_type TEXT NOT NULL CHECK (asset_type ~ '^[a-z][a-z0-9._-]{1,63}$'),
 identity_record JSONB NOT NULL CHECK (jsonb_typeof(identity_record)='object'),
 record_sha256 CHAR(64) NOT NULL CHECK (record_sha256 ~ '^[a-f0-9]{64}$'),
 created_by UUID NOT NULL REFERENCES axis_accounts(id) ON DELETE RESTRICT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY (tenant_id,asset_ref)
);
ALTER TABLE axis_universal_assets ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_universal_assets FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_universal_assets_tenant_scope ON axis_universal_assets;
CREATE POLICY axis_universal_assets_tenant_scope ON axis_universal_assets
 USING (tenant_id=axis_current_tenant_id())
 WITH CHECK (tenant_id=axis_current_tenant_id());
CREATE INDEX IF NOT EXISTS axis_universal_assets_domain_idx
 ON axis_universal_assets(tenant_id,mobility_domain,created_at DESC,asset_ref);
CREATE OR REPLACE FUNCTION axis_universal_assets_immutable() RETURNS trigger
LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'AXIS asset identity records are append-only'; END $$;
DROP TRIGGER IF EXISTS axis_universal_assets_no_mutation ON axis_universal_assets;
CREATE TRIGGER axis_universal_assets_no_mutation BEFORE UPDATE OR DELETE ON axis_universal_assets
 FOR EACH ROW EXECUTE FUNCTION axis_universal_assets_immutable();
REVOKE ALL ON axis_universal_assets FROM PUBLIC;
COMMIT;
