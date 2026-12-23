-- AXIS Road Vehicle Configuration & Component Lifecycle v0.1.0
-- Apply after 001_road_asset_identity.sql. DBA review required.
BEGIN;

-- A composite unique key is required for the asset-bound component foreign key.
CREATE UNIQUE INDEX IF NOT EXISTS axis_road_components_asset_component_uq
  ON axis_road_components(tenant_id, asset_ref, component_ref);

CREATE TABLE IF NOT EXISTS axis_road_component_events (
  tenant_id UUID NOT NULL,
  event_ref TEXT NOT NULL CHECK (event_ref ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  asset_ref TEXT NOT NULL,
  component_ref TEXT NOT NULL,
  event_type TEXT NOT NULL CHECK (event_type IN ('installed','removed','replaced','inspected','transferred','status_corrected')),
  occurred_at TIMESTAMPTZ NOT NULL,
  details JSONB NOT NULL CHECK (jsonb_typeof(details) = 'object'),
  details_sha256 TEXT NOT NULL CHECK (details_sha256 ~ '^[0-9a-f]{64}$'),
  provenance JSONB NOT NULL CHECK (jsonb_typeof(provenance) = 'object'),
  provenance_sha256 TEXT NOT NULL CHECK (provenance_sha256 ~ '^[0-9a-f]{64}$'),
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, event_ref),
  FOREIGN KEY (tenant_id, asset_ref, component_ref)
    REFERENCES axis_road_components(tenant_id, asset_ref, component_ref) ON DELETE RESTRICT,
  FOREIGN KEY (created_by) REFERENCES axis_accounts(id) ON DELETE RESTRICT
);
ALTER TABLE axis_road_component_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_road_component_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_road_component_events_tenant_scope ON axis_road_component_events;
CREATE POLICY axis_road_component_events_tenant_scope ON axis_road_component_events
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE INDEX IF NOT EXISTS axis_road_component_events_history_idx
  ON axis_road_component_events(tenant_id, asset_ref, component_ref, occurred_at, event_ref);

DROP TRIGGER IF EXISTS axis_road_component_events_immutable ON axis_road_component_events;
CREATE TRIGGER axis_road_component_events_immutable
  BEFORE UPDATE OR DELETE ON axis_road_component_events
  FOR EACH ROW EXECUTE FUNCTION axis_road_reject_mutation();

COMMIT;
