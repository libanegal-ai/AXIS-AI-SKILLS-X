-- AXIS Road Asset Identity Engine v0.1.0
-- Requires identity migrations defining axis_current_tenant_id() and axis_current_actor_id().
-- DBA/security review required; use a non-owner application role without BYPASSRLS.
BEGIN;

CREATE TABLE IF NOT EXISTS axis_road_assets (
  tenant_id UUID NOT NULL,
  asset_ref TEXT NOT NULL CHECK (asset_ref ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  asset_type TEXT NOT NULL CHECK (asset_type IN ('passenger_vehicle','light_commercial_vehicle','heavy_road_vehicle','motorcycle','trailer','other_road_asset')),
  identity_record JSONB NOT NULL CHECK (jsonb_typeof(identity_record) = 'object'),
  record_sha256 TEXT NOT NULL CHECK (record_sha256 ~ '^[0-9a-f]{64}$'),
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, asset_ref),
  FOREIGN KEY (tenant_id) REFERENCES axis_tenants(id) ON DELETE RESTRICT,
  FOREIGN KEY (created_by) REFERENCES axis_accounts(id) ON DELETE RESTRICT
);
ALTER TABLE axis_road_assets ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_road_assets FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_road_assets_tenant_scope ON axis_road_assets;
CREATE POLICY axis_road_assets_tenant_scope ON axis_road_assets
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE TABLE IF NOT EXISTS axis_road_configurations (
  tenant_id UUID NOT NULL,
  asset_ref TEXT NOT NULL,
  configuration_ref TEXT NOT NULL CHECK (configuration_ref ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  configuration JSONB NOT NULL CHECK (jsonb_typeof(configuration) = 'object'),
  configuration_sha256 TEXT NOT NULL CHECK (configuration_sha256 ~ '^[0-9a-f]{64}$'),
  provenance JSONB NOT NULL CHECK (jsonb_typeof(provenance) = 'object'),
  provenance_sha256 TEXT NOT NULL CHECK (provenance_sha256 ~ '^[0-9a-f]{64}$'),
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, asset_ref, configuration_ref),
  FOREIGN KEY (tenant_id, asset_ref) REFERENCES axis_road_assets(tenant_id, asset_ref) ON DELETE RESTRICT,
  FOREIGN KEY (created_by) REFERENCES axis_accounts(id) ON DELETE RESTRICT
);
ALTER TABLE axis_road_configurations ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_road_configurations FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_road_configurations_tenant_scope ON axis_road_configurations;
CREATE POLICY axis_road_configurations_tenant_scope ON axis_road_configurations
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE TABLE IF NOT EXISTS axis_road_components (
  tenant_id UUID NOT NULL,
  component_ref TEXT NOT NULL CHECK (component_ref ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  asset_ref TEXT NOT NULL,
  component_type TEXT NOT NULL CHECK (component_type ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  manufacturer TEXT,
  serial_ref TEXT,
  lifecycle_state TEXT NOT NULL CHECK (lifecycle_state IN ('installed','removed','replaced','unknown')),
  provenance JSONB NOT NULL CHECK (jsonb_typeof(provenance) = 'object'),
  provenance_sha256 TEXT NOT NULL CHECK (provenance_sha256 ~ '^[0-9a-f]{64}$'),
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, component_ref),
  FOREIGN KEY (tenant_id, asset_ref) REFERENCES axis_road_assets(tenant_id, asset_ref) ON DELETE RESTRICT,
  FOREIGN KEY (created_by) REFERENCES axis_accounts(id) ON DELETE RESTRICT
);
ALTER TABLE axis_road_components ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_road_components FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_road_components_tenant_scope ON axis_road_components;
CREATE POLICY axis_road_components_tenant_scope ON axis_road_components
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE INDEX IF NOT EXISTS axis_road_assets_type_idx ON axis_road_assets(tenant_id, asset_type, created_at);
CREATE INDEX IF NOT EXISTS axis_road_components_asset_idx ON axis_road_components(tenant_id, asset_ref, component_ref);

-- Identity assertions and configuration snapshots are immutable. Corrections are
-- new records/refs; never silently rewrite provenance-bearing history.
CREATE OR REPLACE FUNCTION axis_road_reject_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'AXIS road identity records are append-only';
END;
$$;
DROP TRIGGER IF EXISTS axis_road_assets_immutable ON axis_road_assets;
CREATE TRIGGER axis_road_assets_immutable BEFORE UPDATE OR DELETE ON axis_road_assets
  FOR EACH ROW EXECUTE FUNCTION axis_road_reject_mutation();
DROP TRIGGER IF EXISTS axis_road_configurations_immutable ON axis_road_configurations;
CREATE TRIGGER axis_road_configurations_immutable BEFORE UPDATE OR DELETE ON axis_road_configurations
  FOR EACH ROW EXECUTE FUNCTION axis_road_reject_mutation();
DROP TRIGGER IF EXISTS axis_road_components_immutable ON axis_road_components;
CREATE TRIGGER axis_road_components_immutable BEFORE UPDATE OR DELETE ON axis_road_components
  FOR EACH ROW EXECUTE FUNCTION axis_road_reject_mutation();

COMMIT;
