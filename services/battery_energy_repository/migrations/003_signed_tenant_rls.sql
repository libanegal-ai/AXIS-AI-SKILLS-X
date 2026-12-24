-- AXIS Battery & Energy: bind all battery table RLS to cryptographically signed
-- transaction-local tenant context. Apply after identity 001-003, battery
-- integration 001 and battery repository 002. DBA review required.
BEGIN;

DO $$
DECLARE t TEXT;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'axis_battery_assets',
    'axis_battery_evidence',
    'axis_battery_skill_runs',
    'axis_battery_audit_events',
    'axis_battery_regulatory_obligations'
  ] LOOP
    IF to_regclass(t) IS NULL THEN
      RAISE EXCEPTION 'required AXIS Battery table missing: %', t;
    END IF;
  END LOOP;
END $$;

ALTER TABLE axis_battery_assets ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_assets FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS battery_assets_tenant ON axis_battery_assets;
CREATE POLICY battery_assets_tenant ON axis_battery_assets
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

ALTER TABLE axis_battery_evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_evidence FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS battery_evidence_tenant ON axis_battery_evidence;
CREATE POLICY battery_evidence_tenant ON axis_battery_evidence
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

ALTER TABLE axis_battery_skill_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_skill_runs FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS battery_runs_tenant ON axis_battery_skill_runs;
CREATE POLICY battery_runs_tenant ON axis_battery_skill_runs
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

ALTER TABLE axis_battery_audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_audit_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS battery_audit_tenant ON axis_battery_audit_events;
CREATE POLICY battery_audit_tenant ON axis_battery_audit_events
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

ALTER TABLE axis_battery_regulatory_obligations ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_regulatory_obligations FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS battery_regulatory_tenant ON axis_battery_regulatory_obligations;
CREATE POLICY battery_regulatory_tenant ON axis_battery_regulatory_obligations
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

COMMIT;
