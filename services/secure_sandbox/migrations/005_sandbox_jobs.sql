-- AXIS Secure Sandbox durable job ledger v0.1.0
-- Requires the shared AXIS tenant identity functions and transaction adapter.
CREATE TABLE IF NOT EXISTS axis_sandbox_jobs (
  job_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  idempotency_key varchar(128) NOT NULL,
  actor_id uuid NOT NULL,
  skill_id varchar(128) NOT NULL,
  skill_version varchar(128) NOT NULL,
  input_sha256 char(64) NOT NULL CHECK (input_sha256 ~ '^[a-f0-9]{64}$'),
  package_sha256 char(64) NOT NULL CHECK (package_sha256 ~ '^[a-f0-9]{64}$'),
  status varchar(32) NOT NULL CHECK (status IN
    ('running','succeeded','failed','timed_out','reconciliation_required')),
  result_json jsonb,
  execution_id varchar(256),
  started_at timestamptz NOT NULL DEFAULT now(),
  heartbeat_at timestamptz NOT NULL DEFAULT now(),
  completed_at timestamptz,
  reconciliation_lease_until timestamptz,
  reconciliation_attempts integer NOT NULL DEFAULT 0 CHECK (reconciliation_attempts >= 0),
  UNIQUE (tenant_id, idempotency_key),
  UNIQUE (tenant_id, job_id)
);
CREATE INDEX IF NOT EXISTS axis_sandbox_jobs_recovery_idx
  ON axis_sandbox_jobs (tenant_id, heartbeat_at)
  WHERE status IN ('running','reconciliation_required');
ALTER TABLE axis_sandbox_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_sandbox_jobs FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_sandbox_jobs_tenant_policy ON axis_sandbox_jobs;
CREATE POLICY axis_sandbox_jobs_tenant_policy ON axis_sandbox_jobs
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());
REVOKE ALL ON axis_sandbox_jobs FROM PUBLIC;
-- Grant only the dedicated non-owner application role after reviewing deployment roles.
