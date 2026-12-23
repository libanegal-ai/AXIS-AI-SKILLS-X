-- Proposed PostgreSQL migration. Requires DBA review and trusted transaction-local tenant context.
CREATE TABLE IF NOT EXISTS axis_battery_assets (tenant_id UUID NOT NULL, asset_ref TEXT NOT NULL, identity_record JSONB NOT NULL DEFAULT '{}'::jsonb, created_at TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY(tenant_id,asset_ref));
CREATE TABLE IF NOT EXISTS axis_battery_evidence (tenant_id UUID NOT NULL, evidence_ref TEXT NOT NULL, asset_ref TEXT, evidence_type TEXT NOT NULL, source_ref TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('missing','supplied','under_review','accepted','rejected','expired','superseded','restricted')), provenance JSONB NOT NULL DEFAULT '{}'::jsonb, permission_ref TEXT, integrity_hash TEXT, created_at TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY(tenant_id,evidence_ref), FOREIGN KEY(tenant_id,asset_ref) REFERENCES axis_battery_assets(tenant_id,asset_ref));
CREATE TABLE IF NOT EXISTS axis_battery_skill_runs (tenant_id UUID NOT NULL, run_id UUID NOT NULL, request_id TEXT NOT NULL, asset_ref TEXT NOT NULL, skill_id TEXT NOT NULL, status TEXT NOT NULL, output_state TEXT, result_ref TEXT, created_at TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY(tenant_id,run_id), FOREIGN KEY(tenant_id,asset_ref) REFERENCES axis_battery_assets(tenant_id,asset_ref));
CREATE TABLE IF NOT EXISTS axis_battery_audit_events (tenant_id UUID NOT NULL, event_id UUID NOT NULL, actor_id TEXT NOT NULL, request_id TEXT NOT NULL, event_type TEXT NOT NULL, event_payload JSONB NOT NULL, occurred_at TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY(tenant_id,event_id));
ALTER TABLE axis_battery_assets ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_skill_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_assets FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_evidence FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_skill_runs FORCE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_audit_events FORCE ROW LEVEL SECURITY;
CREATE POLICY battery_assets_tenant ON axis_battery_assets USING(tenant_id=current_setting('app.current_tenant_id',true)::uuid) WITH CHECK(tenant_id=current_setting('app.current_tenant_id',true)::uuid);
CREATE POLICY battery_evidence_tenant ON axis_battery_evidence USING(tenant_id=current_setting('app.current_tenant_id',true)::uuid) WITH CHECK(tenant_id=current_setting('app.current_tenant_id',true)::uuid);
CREATE POLICY battery_runs_tenant ON axis_battery_skill_runs USING(tenant_id=current_setting('app.current_tenant_id',true)::uuid) WITH CHECK(tenant_id=current_setting('app.current_tenant_id',true)::uuid);
CREATE POLICY battery_audit_tenant ON axis_battery_audit_events USING(tenant_id=current_setting('app.current_tenant_id',true)::uuid) WITH CHECK(tenant_id=current_setting('app.current_tenant_id',true)::uuid);
