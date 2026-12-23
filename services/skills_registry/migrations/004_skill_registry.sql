-- AXIS tenant-scoped immutable Skill version metadata.
-- Requires the shared AXIS tenant identity functions used by existing migrations.
CREATE TABLE IF NOT EXISTS axis_skill_registry_versions (
    tenant_id UUID NOT NULL,
    skill_id VARCHAR(128) NOT NULL,
    skill_version VARCHAR(100) NOT NULL,
    manifest_version VARCHAR(32) NOT NULL,
    manifest_json JSONB NOT NULL,
    manifest_sha256 CHAR(64) NOT NULL,
    package_sha256 CHAR(64) NOT NULL,
    source_commit CHAR(40) NOT NULL,
    lifecycle_status VARCHAR(32) NOT NULL CHECK (lifecycle_status IN ('draft','under_review','approved_for_testing')),
    created_by UUID NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (tenant_id, skill_id, skill_version),
    CHECK (manifest_sha256 ~ '^[a-f0-9]{64}$'),
    CHECK (package_sha256 ~ '^[a-f0-9]{64}$'),
    CHECK (source_commit ~ '^[a-f0-9]{40}$')
);
ALTER TABLE axis_skill_registry_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_skill_registry_versions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_skill_registry_tenant_policy ON axis_skill_registry_versions;
CREATE POLICY axis_skill_registry_tenant_policy ON axis_skill_registry_versions
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE OR REPLACE FUNCTION axis_skill_registry_immutable()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'AXIS Skill registry versions are immutable; create a new semantic version';
END;
$$;
DROP TRIGGER IF EXISTS axis_skill_registry_no_update ON axis_skill_registry_versions;
CREATE TRIGGER axis_skill_registry_no_update
  BEFORE UPDATE OR DELETE ON axis_skill_registry_versions
  FOR EACH ROW EXECUTE FUNCTION axis_skill_registry_immutable();
