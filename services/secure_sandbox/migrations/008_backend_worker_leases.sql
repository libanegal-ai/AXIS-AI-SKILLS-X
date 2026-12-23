-- AXIS durable backend worker leases v0.1.0
-- Apply after 007_durable_backend_container_identity.sql.
ALTER TABLE axis_sandbox_backend_executions
  ADD COLUMN IF NOT EXISTS worker_lease_until timestamptz,
  ADD COLUMN IF NOT EXISTS worker_attempts integer NOT NULL DEFAULT 0
    CHECK (worker_attempts >= 0),
  ADD COLUMN IF NOT EXISTS last_worker_error varchar(256);
CREATE INDEX IF NOT EXISTS axis_sandbox_backend_worker_claim_idx
  ON axis_sandbox_backend_executions (tenant_id, status, worker_lease_until, created_at)
  WHERE status = 'accepted';
