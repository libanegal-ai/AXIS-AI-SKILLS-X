-- AXIS Road Vehicle Data Repository & Evidence Ledger v0.1.0
-- Requires road identity migration 001 and identity functions/tables.
-- DBA/security review and explicit grants required before deployment.
BEGIN;

CREATE TABLE IF NOT EXISTS axis_road_data_batches (
  tenant_id UUID NOT NULL,
  request_id TEXT NOT NULL CHECK (request_id ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  asset_ref TEXT NOT NULL,
  purpose TEXT NOT NULL CHECK (purpose IN ('vehicle_intelligence','maintenance_evidence','fleet_reporting')),
  source_metadata JSONB NOT NULL CHECK (jsonb_typeof(source_metadata)='object'),
  permission_metadata JSONB NOT NULL CHECK (jsonb_typeof(permission_metadata)='object'),
  payload_sha256 TEXT NOT NULL CHECK (payload_sha256 ~ '^[0-9a-f]{64}$'),
  quality_summary JSONB NOT NULL CHECK (jsonb_typeof(quality_summary)='object'),
  engine_version TEXT NOT NULL,
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, request_id),
  FOREIGN KEY (tenant_id, asset_ref) REFERENCES axis_road_assets(tenant_id, asset_ref) ON DELETE RESTRICT,
  FOREIGN KEY (created_by) REFERENCES axis_accounts(id) ON DELETE RESTRICT
);
ALTER TABLE axis_road_data_batches ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_road_data_batches FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_road_data_batches_tenant_scope ON axis_road_data_batches;
CREATE POLICY axis_road_data_batches_tenant_scope ON axis_road_data_batches
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE TABLE IF NOT EXISTS axis_road_data_observations (
  tenant_id UUID NOT NULL,
  request_id TEXT NOT NULL,
  observation_index INTEGER NOT NULL CHECK (observation_index >= 0),
  observation JSONB NOT NULL CHECK (jsonb_typeof(observation)='object'),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, request_id, observation_index),
  FOREIGN KEY (tenant_id, request_id) REFERENCES axis_road_data_batches(tenant_id, request_id) ON DELETE RESTRICT
);
ALTER TABLE axis_road_data_observations ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_road_data_observations FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_road_data_observations_tenant_scope ON axis_road_data_observations;
CREATE POLICY axis_road_data_observations_tenant_scope ON axis_road_data_observations
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE TABLE IF NOT EXISTS axis_road_evidence_ledger (
  tenant_id UUID NOT NULL,
  evidence_ref TEXT NOT NULL CHECK (evidence_ref ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  request_id TEXT NOT NULL,
  asset_ref TEXT NOT NULL,
  evidence_type TEXT NOT NULL CHECK (evidence_type ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  object_key TEXT NOT NULL CHECK (object_key ~ '^[A-Za-z0-9][A-Za-z0-9._:/-]*
  sha256 TEXT NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
  provenance JSONB NOT NULL CHECK (jsonb_typeof(provenance)='object'),
  permission_ref TEXT NOT NULL CHECK (permission_ref ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, evidence_ref),
  FOREIGN KEY (tenant_id, request_id) REFERENCES axis_road_data_batches(tenant_id, request_id) ON DELETE RESTRICT,
  FOREIGN KEY (tenant_id, asset_ref) REFERENCES axis_road_assets(tenant_id, asset_ref) ON DELETE RESTRICT,
  FOREIGN KEY (created_by) REFERENCES axis_accounts(id) ON DELETE RESTRICT
);
ALTER TABLE axis_road_evidence_ledger ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_road_evidence_ledger FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_road_evidence_tenant_scope ON axis_road_evidence_ledger;
CREATE POLICY axis_road_evidence_tenant_scope ON axis_road_evidence_ledger
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE OR REPLACE FUNCTION axis_road_data_reject_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'AXIS road data/evidence ledger records are append-only'; END; $$;
DROP TRIGGER IF EXISTS axis_road_data_batches_immutable ON axis_road_data_batches;
CREATE TRIGGER axis_road_data_batches_immutable BEFORE UPDATE OR DELETE ON axis_road_data_batches FOR EACH ROW EXECUTE FUNCTION axis_road_data_reject_mutation();
DROP TRIGGER IF EXISTS axis_road_data_observations_immutable ON axis_road_data_observations;
CREATE TRIGGER axis_road_data_observations_immutable BEFORE UPDATE OR DELETE ON axis_road_data_observations FOR EACH ROW EXECUTE FUNCTION axis_road_data_reject_mutation();
DROP TRIGGER IF EXISTS axis_road_evidence_immutable ON axis_road_evidence_ledger;
CREATE TRIGGER axis_road_evidence_immutable BEFORE UPDATE OR DELETE ON axis_road_evidence_ledger FOR EACH ROW EXECUTE FUNCTION axis_road_data_reject_mutation();

CREATE INDEX IF NOT EXISTS axis_road_data_asset_created_idx ON axis_road_data_batches(tenant_id,asset_ref,created_at DESC);
CREATE INDEX IF NOT EXISTS axis_road_observation_batch_idx ON axis_road_data_observations(tenant_id,request_id,observation_index);
CREATE INDEX IF NOT EXISTS axis_road_evidence_batch_idx ON axis_road_evidence_ledger(tenant_id,request_id,created_at);
COMMIT;
 AND length(object_key) <= 512),
  sha256 TEXT NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
  provenance JSONB NOT NULL CHECK (jsonb_typeof(provenance)='object'),
  permission_ref TEXT NOT NULL CHECK (permission_ref ~ '^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$'),
  created_by UUID NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, evidence_ref),
  FOREIGN KEY (tenant_id, request_id) REFERENCES axis_road_data_batches(tenant_id, request_id) ON DELETE RESTRICT,
  FOREIGN KEY (tenant_id, asset_ref) REFERENCES axis_road_assets(tenant_id, asset_ref) ON DELETE RESTRICT,
  FOREIGN KEY (created_by) REFERENCES axis_accounts(id) ON DELETE RESTRICT
);
ALTER TABLE axis_road_evidence_ledger ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_road_evidence_ledger FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_road_evidence_tenant_scope ON axis_road_evidence_ledger;
CREATE POLICY axis_road_evidence_tenant_scope ON axis_road_evidence_ledger
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE OR REPLACE FUNCTION axis_road_data_reject_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'AXIS road data/evidence ledger records are append-only'; END; $$;
DROP TRIGGER IF EXISTS axis_road_data_batches_immutable ON axis_road_data_batches;
CREATE TRIGGER axis_road_data_batches_immutable BEFORE UPDATE OR DELETE ON axis_road_data_batches FOR EACH ROW EXECUTE FUNCTION axis_road_data_reject_mutation();
DROP TRIGGER IF EXISTS axis_road_data_observations_immutable ON axis_road_data_observations;
CREATE TRIGGER axis_road_data_observations_immutable BEFORE UPDATE OR DELETE ON axis_road_data_observations FOR EACH ROW EXECUTE FUNCTION axis_road_data_reject_mutation();
DROP TRIGGER IF EXISTS axis_road_evidence_immutable ON axis_road_evidence_ledger;
CREATE TRIGGER axis_road_evidence_immutable BEFORE UPDATE OR DELETE ON axis_road_evidence_ledger FOR EACH ROW EXECUTE FUNCTION axis_road_data_reject_mutation();

CREATE INDEX IF NOT EXISTS axis_road_data_asset_created_idx ON axis_road_data_batches(tenant_id,asset_ref,created_at DESC);
CREATE INDEX IF NOT EXISTS axis_road_observation_batch_idx ON axis_road_data_observations(tenant_id,request_id,observation_index);
CREATE INDEX IF NOT EXISTS axis_road_evidence_batch_idx ON axis_road_evidence_ledger(tenant_id,request_id,created_at);
COMMIT;
