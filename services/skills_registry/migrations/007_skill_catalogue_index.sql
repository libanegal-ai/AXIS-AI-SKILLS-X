-- Bounded tenant catalogue discovery index.
CREATE INDEX IF NOT EXISTS axis_skill_registry_catalogue_idx
 ON axis_skill_registry_versions(tenant_id,lifecycle_status,created_at DESC,skill_id,skill_version);
