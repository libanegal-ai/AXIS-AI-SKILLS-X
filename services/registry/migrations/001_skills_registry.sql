-- AXIS Skills Registry persistence contract.
-- Review roles, tenant context and backup policy before applying in any environment.
BEGIN;
CREATE TABLE IF NOT EXISTS axis_skill_versions (
 skill_id TEXT NOT NULL CHECK (skill_id ~ '^[a-z0-9][a-z0-9._-]{2,127}$'),
 skill_version TEXT NOT NULL,
 publisher_id TEXT NOT NULL,
 manifest JSONB NOT NULL,
 manifest_sha256 CHAR(64) NOT NULL,
 lifecycle_status TEXT NOT NULL CHECK (lifecycle_status IN ('draft','under_review','approved_for_testing','published','deprecated','revoked')),
 visibility TEXT NOT NULL CHECK (visibility IN ('public','private')),
 tenant_id UUID,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(skill_id,skill_version),
 CHECK ((visibility='private' AND tenant_id IS NOT NULL) OR visibility='public')
);
CREATE INDEX IF NOT EXISTS axis_skill_versions_discovery_idx
 ON axis_skill_versions(lifecycle_status,visibility,skill_id);
CREATE INDEX IF NOT EXISTS axis_skill_versions_publisher_idx
 ON axis_skill_versions(publisher_id,created_at DESC);
CREATE TABLE IF NOT EXISTS axis_skill_lifecycle_audit (
 id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 skill_id TEXT NOT NULL,
 skill_version TEXT NOT NULL,
 actor_id TEXT NOT NULL,
 from_status TEXT,
 to_status TEXT NOT NULL,
 reason TEXT,
 occurred_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 FOREIGN KEY(skill_id,skill_version) REFERENCES axis_skill_versions(skill_id,skill_version) ON DELETE RESTRICT
);
CREATE OR REPLACE FUNCTION axis_skill_manifest_immutable()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.skill_id<>OLD.skill_id OR NEW.skill_version<>OLD.skill_version OR
    NEW.publisher_id<>OLD.publisher_id OR NEW.manifest<>OLD.manifest OR
    NEW.manifest_sha256<>OLD.manifest_sha256 OR NEW.visibility<>OLD.visibility OR
    NEW.tenant_id IS DISTINCT FROM OLD.tenant_id THEN
  RAISE EXCEPTION 'Skill version content and ownership are immutable';
 END IF;
 RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS axis_skill_version_immutable ON axis_skill_versions;
CREATE TRIGGER axis_skill_version_immutable BEFORE UPDATE ON axis_skill_versions
 FOR EACH ROW EXECUTE FUNCTION axis_skill_manifest_immutable();
CREATE OR REPLACE FUNCTION axis_skill_audit_immutable()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'Skill lifecycle audit is append-only'; END $$;
DROP TRIGGER IF EXISTS axis_skill_audit_no_change ON axis_skill_lifecycle_audit;
CREATE TRIGGER axis_skill_audit_no_change BEFORE UPDATE OR DELETE ON axis_skill_lifecycle_audit
 FOR EACH ROW EXECUTE FUNCTION axis_skill_audit_immutable();
ALTER TABLE axis_skill_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_skill_versions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_skill_visibility ON axis_skill_versions;
CREATE POLICY axis_skill_visibility ON axis_skill_versions
 USING (visibility='public' OR tenant_id=axis_current_tenant_id())
 WITH CHECK (visibility='public' OR tenant_id=axis_current_tenant_id());
ALTER TABLE axis_skill_lifecycle_audit ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_skill_lifecycle_audit FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_skill_audit_tenant ON axis_skill_lifecycle_audit;
CREATE POLICY axis_skill_audit_tenant ON axis_skill_lifecycle_audit
 USING (EXISTS (SELECT 1 FROM axis_skill_versions v WHERE v.skill_id=axis_skill_lifecycle_audit.skill_id
 AND v.skill_version=axis_skill_lifecycle_audit.skill_version
 AND (v.visibility='public' OR v.tenant_id=axis_current_tenant_id())));
REVOKE ALL ON axis_skill_versions,axis_skill_lifecycle_audit FROM PUBLIC;
COMMIT;
