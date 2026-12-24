-- AXIS tenant-scoped infrastructure graph snapshots and authorised source events.
-- Apply only after production identity context functions are provisioned.
-- axis_current_tenant_id() must derive tenant from trusted signed server context,
-- never from request or event payload fields.
BEGIN;

CREATE TABLE IF NOT EXISTS axis_infrastructure_graph_snapshots (
  snapshot_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  graph_sha256 char(64) NOT NULL CHECK (graph_sha256 ~ '^[a-f0-9]{64}$'),
  graph_json jsonb NOT NULL CHECK (jsonb_typeof(graph_json)='object'),
  source_record_count integer NOT NULL CHECK (source_record_count > 0),
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, graph_sha256)
);
CREATE INDEX IF NOT EXISTS axis_infra_graph_latest_idx
  ON axis_infrastructure_graph_snapshots(tenant_id, created_at DESC);

CREATE TABLE IF NOT EXISTS axis_infrastructure_source_events (
  event_row_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  source_ref varchar(256) NOT NULL,
  event_id varchar(256) NOT NULL,
  idempotency_key varchar(256) NOT NULL,
  event_type varchar(128) NOT NULL,
  asset_ref varchar(256) NOT NULL,
  observed_at timestamptz NOT NULL,
  event_json jsonb NOT NULL CHECK (jsonb_typeof(event_json)='object'),
  payload_sha256 char(64) NOT NULL CHECK (payload_sha256 ~ '^[a-f0-9]{64}$'),
  received_at timestamptz NOT NULL DEFAULT now(),
  review_status varchar(32) NOT NULL DEFAULT 'ACCEPTED_FOR_REVIEW'
    CHECK (review_status IN ('ACCEPTED_FOR_REVIEW','REVIEWED','REJECTED')),
  UNIQUE (tenant_id, source_ref, idempotency_key),
  UNIQUE (tenant_id, source_ref, event_id)
);
CREATE INDEX IF NOT EXISTS axis_infra_events_asset_time_idx
  ON axis_infrastructure_source_events(tenant_id, asset_ref, observed_at DESC);

ALTER TABLE axis_infrastructure_graph_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_infrastructure_graph_snapshots FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_infrastructure_graph_snapshots_tenant_policy ON axis_infrastructure_graph_snapshots;
CREATE POLICY axis_infrastructure_graph_snapshots_tenant_policy
  ON axis_infrastructure_graph_snapshots
  USING (tenant_id=axis_current_tenant_id())
  WITH CHECK (tenant_id=axis_current_tenant_id());

ALTER TABLE axis_infrastructure_source_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_infrastructure_source_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_infrastructure_source_events_tenant_policy ON axis_infrastructure_source_events;
CREATE POLICY axis_infrastructure_source_events_tenant_policy
  ON axis_infrastructure_source_events
  USING (tenant_id=axis_current_tenant_id())
  WITH CHECK (tenant_id=axis_current_tenant_id());

-- No public grants. Provision least-privilege runtime grants after role creation.
REVOKE ALL ON axis_infrastructure_graph_snapshots, axis_infrastructure_source_events FROM PUBLIC;
COMMIT;
