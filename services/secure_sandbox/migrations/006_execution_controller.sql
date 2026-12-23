-- AXIS durable execution controller ledger v0.1.0
-- Apply after 005_sandbox_jobs.sql using a reviewed non-owner application role.
CREATE TABLE IF NOT EXISTS axis_sandbox_dispatch_outbox (
  outbox_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  job_id uuid NOT NULL,
  event_type varchar(64) NOT NULL CHECK (event_type = 'sandbox.execution.dispatch'),
  payload_json jsonb NOT NULL,
  status varchar(16) NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending','leased','delivered','dead_letter')),
  attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0),
  available_at timestamptz NOT NULL DEFAULT now(),
  lease_until timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  delivered_at timestamptz,
  UNIQUE (tenant_id, job_id, event_type),
  FOREIGN KEY (tenant_id, job_id)
    REFERENCES axis_sandbox_jobs (tenant_id, job_id)
);
CREATE INDEX IF NOT EXISTS axis_sandbox_dispatch_claim_idx
  ON axis_sandbox_dispatch_outbox (tenant_id, available_at, created_at)
  WHERE status IN ('pending','leased');

CREATE TABLE IF NOT EXISTS axis_sandbox_backend_executions (
  backend_record_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  job_id uuid NOT NULL,
  backend_execution_id varchar(256),
  status varchar(32) NOT NULL
    CHECK (status IN ('accepted','running','succeeded','failed','timed_out',
                      'cleanup_pending','reconciliation_required','cancel_requested','cancelled')),
  execution_spec_sha256 char(64) NOT NULL
    CHECK (execution_spec_sha256 ~ '^[a-f0-9]{64}$'),
  output_json jsonb,
  output_sha256 char(64)
    CHECK (output_sha256 IS NULL OR output_sha256 ~ '^[a-f0-9]{64}$'),
  cleanup_confirmed boolean NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, job_id),
  UNIQUE (backend_execution_id),
  FOREIGN KEY (tenant_id, job_id)
    REFERENCES axis_sandbox_jobs (tenant_id, job_id)
);
CREATE INDEX IF NOT EXISTS axis_sandbox_backend_execution_status_idx
  ON axis_sandbox_backend_executions (tenant_id, status, updated_at);

ALTER TABLE axis_sandbox_dispatch_outbox ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_sandbox_dispatch_outbox FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_sandbox_dispatch_outbox_tenant_policy ON axis_sandbox_dispatch_outbox;
CREATE POLICY axis_sandbox_dispatch_outbox_tenant_policy
  ON axis_sandbox_dispatch_outbox
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

ALTER TABLE axis_sandbox_backend_executions ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_sandbox_backend_executions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_sandbox_backend_executions_tenant_policy ON axis_sandbox_backend_executions;
CREATE POLICY axis_sandbox_backend_executions_tenant_policy
  ON axis_sandbox_backend_executions
  USING (tenant_id = axis_current_tenant_id())
  WITH CHECK (tenant_id = axis_current_tenant_id());

REVOKE ALL ON axis_sandbox_dispatch_outbox FROM PUBLIC;
REVOKE ALL ON axis_sandbox_backend_executions FROM PUBLIC;
-- Explicit grants to the dedicated controller role must be reviewed and applied per environment.
