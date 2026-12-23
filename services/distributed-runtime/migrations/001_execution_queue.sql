-- AXIS distributed execution persistence contract (PostgreSQL).
-- Apply only after reviewing table ownership, application roles and tenant context functions.
BEGIN;

CREATE TABLE IF NOT EXISTS axis_execution_jobs (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 tenant_id UUID NOT NULL,
 actor_id UUID NOT NULL,
 request_id TEXT NOT NULL,
 correlation_id TEXT NOT NULL,
 skill_id TEXT NOT NULL,
 skill_version TEXT NOT NULL,
 environment TEXT NOT NULL CHECK (environment IN ('test','staging','production')),
 idempotency_key TEXT NOT NULL,
 payload JSONB NOT NULL,
 payload_sha256 CHAR(64) NOT NULL,
 status TEXT NOT NULL DEFAULT 'queued' CHECK (status IN ('queued','leased','completed','retry_wait','dead_lettered','cancelled')),
 attempt INTEGER NOT NULL DEFAULT 1 CHECK (attempt > 0),
 max_attempts INTEGER NOT NULL DEFAULT 5 CHECK (max_attempts > 0),
 available_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 lease_owner TEXT,
 lease_expires_at TIMESTAMPTZ,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 completed_at TIMESTAMPTZ,
 UNIQUE (tenant_id,idempotency_key),
 CHECK ((status = 'leased' AND lease_owner IS NOT NULL AND lease_expires_at IS NOT NULL)
     OR status <> 'leased')
);
CREATE INDEX IF NOT EXISTS axis_execution_jobs_ready_idx
 ON axis_execution_jobs(status,available_at) WHERE status IN ('queued','retry_wait');
CREATE INDEX IF NOT EXISTS axis_execution_jobs_tenant_idx
 ON axis_execution_jobs(tenant_id,created_at DESC);

CREATE TABLE IF NOT EXISTS axis_execution_outbox (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 tenant_id UUID NOT NULL,
 job_id UUID NOT NULL REFERENCES axis_execution_jobs(id) ON DELETE RESTRICT,
 event_type TEXT NOT NULL,
 event_payload JSONB NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 published_at TIMESTAMPTZ,
 publish_attempts INTEGER NOT NULL DEFAULT 0,
 UNIQUE (tenant_id,job_id,event_type)
);
CREATE INDEX IF NOT EXISTS axis_execution_outbox_pending_idx
 ON axis_execution_outbox(created_at) WHERE published_at IS NULL;

CREATE TABLE IF NOT EXISTS axis_execution_inbox (
 tenant_id UUID NOT NULL,
 message_id TEXT NOT NULL,
 idempotency_key TEXT NOT NULL,
 worker_id TEXT NOT NULL,
 state TEXT NOT NULL CHECK (state IN ('in_progress','completed','failed','dead_lettered')),
 result JSONB,
 error_code TEXT,
 started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY (tenant_id,idempotency_key),
 UNIQUE (tenant_id,message_id)
);

CREATE TABLE IF NOT EXISTS axis_execution_attempts (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 tenant_id UUID NOT NULL,
 job_id UUID NOT NULL REFERENCES axis_execution_jobs(id) ON DELETE RESTRICT,
 attempt INTEGER NOT NULL,
 worker_id TEXT NOT NULL,
 outcome TEXT NOT NULL CHECK (outcome IN ('started','completed','retry_scheduled','dead_lettered','lease_expired')),
 error_code TEXT,
 started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 finished_at TIMESTAMPTZ,
 UNIQUE (tenant_id,job_id,attempt)
);

CREATE TABLE IF NOT EXISTS axis_execution_dead_letters (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 tenant_id UUID NOT NULL,
 job_id UUID NOT NULL REFERENCES axis_execution_jobs(id) ON DELETE RESTRICT,
 reason_code TEXT NOT NULL,
 payload_sha256 CHAR(64) NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 resolved_at TIMESTAMPTZ,
 resolution_reference TEXT
);

-- Tenant context is mandatory. Policies fail closed when settings are absent.
DO $$
DECLARE t TEXT;
BEGIN
 FOREACH t IN ARRAY ARRAY['axis_execution_jobs','axis_execution_outbox','axis_execution_inbox','axis_execution_attempts','axis_execution_dead_letters']
 LOOP
  EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY',t);
  EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY',t);
  EXECUTE format('DROP POLICY IF EXISTS tenant_isolation ON %I',t);
  EXECUTE format('CREATE POLICY tenant_isolation ON %I USING (tenant_id = axis_current_tenant_id()) WITH CHECK (tenant_id = axis_current_tenant_id())',t);
 END LOOP;
END $$;

-- Prevent mutation/deletion of attempt and dead-letter evidence; operational state tables
-- remain mutable only through tightly scoped service roles and audited transitions.
CREATE OR REPLACE FUNCTION axis_execution_evidence_immutable()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION 'execution evidence is append-only';
END $$;
DROP TRIGGER IF EXISTS axis_execution_attempts_immutable ON axis_execution_attempts;
CREATE TRIGGER axis_execution_attempts_immutable
 BEFORE UPDATE OR DELETE ON axis_execution_attempts
 FOR EACH ROW EXECUTE FUNCTION axis_execution_evidence_immutable();
DROP TRIGGER IF EXISTS axis_execution_dead_letters_immutable ON axis_execution_dead_letters;
CREATE TRIGGER axis_execution_dead_letters_immutable
 BEFORE UPDATE OR DELETE ON axis_execution_dead_letters
 FOR EACH ROW EXECUTE FUNCTION axis_execution_evidence_immutable();

REVOKE ALL ON axis_execution_jobs,axis_execution_outbox,axis_execution_inbox,
 axis_execution_attempts,axis_execution_dead_letters FROM PUBLIC;

COMMIT;
