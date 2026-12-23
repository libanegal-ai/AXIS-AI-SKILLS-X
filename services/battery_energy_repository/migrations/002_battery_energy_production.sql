-- AXIS Battery & Energy Production Infrastructure v3.0
-- DBA-reviewed deployment only. Run after 001_battery_energy_shared_evidence.sql.
-- The application role must not own these tables or bypass RLS.
ALTER TABLE axis_battery_assets ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ NOT NULL DEFAULT now();
ALTER TABLE axis_battery_evidence ADD COLUMN IF NOT EXISTS object_key TEXT;
ALTER TABLE axis_battery_skill_runs ADD COLUMN IF NOT EXISTS result_payload JSONB NOT NULL DEFAULT '{}'::jsonb;
ALTER TABLE axis_battery_skill_runs ADD COLUMN IF NOT EXISTS evidence_refs JSONB NOT NULL DEFAULT '[]'::jsonb;

CREATE TABLE IF NOT EXISTS axis_battery_regulatory_obligations (
 tenant_id UUID NOT NULL,
 obligation_id TEXT NOT NULL,
 jurisdiction TEXT NOT NULL,
 source_ref TEXT NOT NULL,
 title TEXT NOT NULL,
 applicability TEXT NOT NULL,
 effective_from DATE,
 legal_status TEXT NOT NULL CHECK(legal_status IN ('legal_review','reviewed','not_applicable','superseded')),
 review_state TEXT NOT NULL CHECK(review_state IN ('requires_review','approved_by_legal_owner','rejected','superseded')),
 details JSONB NOT NULL DEFAULT '{}'::jsonb,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(tenant_id,obligation_id)
);
ALTER TABLE axis_battery_regulatory_obligations ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_battery_regulatory_obligations FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS battery_regulatory_tenant ON axis_battery_regulatory_obligations;
CREATE POLICY battery_regulatory_tenant ON axis_battery_regulatory_obligations
 USING(tenant_id=current_setting('app.current_tenant_id',true)::uuid)
 WITH CHECK(tenant_id=current_setting('app.current_tenant_id',true)::uuid);

-- Append-only audit and evidence metadata. Status transitions must be represented
-- by new evidence versions/events in a future reviewed migration, not UPDATE/DELETE.
CREATE OR REPLACE FUNCTION axis_battery_reject_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'AXIS append-only record cannot be changed'; END; $$;
DROP TRIGGER IF EXISTS axis_battery_audit_immutable ON axis_battery_audit_events;
CREATE TRIGGER axis_battery_audit_immutable BEFORE UPDATE OR DELETE ON axis_battery_audit_events
 FOR EACH ROW EXECUTE FUNCTION axis_battery_reject_mutation();
DROP TRIGGER IF EXISTS axis_battery_evidence_immutable ON axis_battery_evidence;
CREATE TRIGGER axis_battery_evidence_immutable BEFORE UPDATE OR DELETE ON axis_battery_evidence
 FOR EACH ROW EXECUTE FUNCTION axis_battery_reject_mutation();
DROP TRIGGER IF EXISTS axis_battery_regulatory_immutable ON axis_battery_regulatory_obligations;
CREATE TRIGGER axis_battery_regulatory_immutable BEFORE UPDATE OR DELETE ON axis_battery_regulatory_obligations
 FOR EACH ROW EXECUTE FUNCTION axis_battery_reject_mutation();

CREATE INDEX IF NOT EXISTS axis_battery_evidence_asset_idx ON axis_battery_evidence(tenant_id,asset_ref,created_at);
CREATE INDEX IF NOT EXISTS axis_battery_skill_runs_asset_idx ON axis_battery_skill_runs(tenant_id,asset_ref,created_at);
CREATE INDEX IF NOT EXISTS axis_battery_regulatory_jurisdiction_idx ON axis_battery_regulatory_obligations(tenant_id,jurisdiction,obligation_id);
