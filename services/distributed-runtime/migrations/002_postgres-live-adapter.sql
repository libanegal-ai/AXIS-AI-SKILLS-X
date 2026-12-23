-- AXIS PostgreSQL-backed durable queue adapter schema, migration 002.
-- Prerequisite: identity migrations 001 and 002, including tenant context functions.
-- Apply as a migration owner; runtime roles must be non-owner and NOBYPASSRLS.
BEGIN;

ALTER TABLE axis_execution_jobs
 ADD COLUMN IF NOT EXISTS message_id TEXT,
 ADD COLUMN IF NOT EXISTS issued_at BIGINT,
 ADD COLUMN IF NOT EXISTS expires_at BIGINT,
 ADD COLUMN IF NOT EXISTS signature TEXT,
 ADD COLUMN IF NOT EXISTS envelope_json JSONB;

-- Existing prototype rows, if any, are marked for operator review rather than fabricated.
UPDATE axis_execution_jobs SET
 message_id = COALESCE(message_id,'legacy-'||id::text),
 issued_at = COALESCE(issued_at,extract(epoch FROM created_at)::bigint),
 expires_at = COALESCE(expires_at,extract(epoch FROM created_at)::bigint+1),
 signature = COALESCE(signature,'legacy-untrusted'),
 envelope_json = COALESCE(envelope_json,'{}'::jsonb)
WHERE message_id IS NULL OR issued_at IS NULL OR expires_at IS NULL OR signature IS NULL OR envelope_json IS NULL;
ALTER TABLE axis_execution_jobs ALTER COLUMN message_id SET NOT NULL;
ALTER TABLE axis_execution_jobs ALTER COLUMN issued_at SET NOT NULL;
ALTER TABLE axis_execution_jobs ALTER COLUMN expires_at SET NOT NULL;
ALTER TABLE axis_execution_jobs ALTER COLUMN signature SET NOT NULL;
ALTER TABLE axis_execution_jobs ALTER COLUMN envelope_json SET NOT NULL;

ALTER TABLE axis_execution_jobs ADD CONSTRAINT axis_execution_jobs_tenant_fk
 FOREIGN KEY (tenant_id) REFERENCES axis_tenants(id) ON DELETE RESTRICT NOT VALID;
ALTER TABLE axis_execution_jobs ADD CONSTRAINT axis_execution_jobs_actor_fk
 FOREIGN KEY (actor_id) REFERENCES axis_accounts(id) ON DELETE RESTRICT NOT VALID;
ALTER TABLE axis_execution_jobs ADD CONSTRAINT axis_execution_jobs_envelope_time_ck
 CHECK (expires_at > issued_at) NOT VALID;
ALTER TABLE axis_execution_jobs ADD CONSTRAINT axis_execution_jobs_payload_hash_ck
 CHECK (payload_sha256 ~ '^[0-9a-f]{64}
CREATE UNIQUE INDEX IF NOT EXISTS axis_execution_jobs_tenant_message_uq ON axis_execution_jobs(tenant_id,message_id);
ALTER TABLE axis_execution_jobs ADD CONSTRAINT axis_execution_jobs_tenant_id_id_uq UNIQUE (tenant_id,id);

-- Enforce tenant-consistent foreign keys; remove single-column FKs created by migration 001.
ALTER TABLE axis_execution_outbox DROP CONSTRAINT IF EXISTS axis_execution_outbox_job_id_fkey;
ALTER TABLE axis_execution_outbox ADD CONSTRAINT axis_execution_outbox_tenant_job_fk
 FOREIGN KEY (tenant_id,job_id) REFERENCES axis_execution_jobs(tenant_id,id) ON DELETE RESTRICT;
ALTER TABLE axis_execution_attempts DROP CONSTRAINT IF EXISTS axis_execution_attempts_job_id_fkey;
ALTER TABLE axis_execution_attempts ADD CONSTRAINT axis_execution_attempts_tenant_job_fk
 FOREIGN KEY (tenant_id,job_id) REFERENCES axis_execution_jobs(tenant_id,id) ON DELETE RESTRICT;
ALTER TABLE axis_execution_dead_letters DROP CONSTRAINT IF EXISTS axis_execution_dead_letters_job_id_fkey;
ALTER TABLE axis_execution_dead_letters ADD CONSTRAINT axis_execution_dead_letters_tenant_job_fk
 FOREIGN KEY (tenant_id,job_id) REFERENCES axis_execution_jobs(tenant_id,id) ON DELETE RESTRICT;

ALTER TABLE axis_execution_inbox ADD COLUMN IF NOT EXISTS lease_expires_at TIMESTAMPTZ;
ALTER TABLE axis_execution_attempts DROP CONSTRAINT IF EXISTS axis_execution_attempts_tenant_id_job_id_attempt_key;
ALTER TABLE axis_execution_attempts ADD CONSTRAINT axis_execution_attempts_tenant_job_attempt_outcome_uq
 UNIQUE (tenant_id,job_id,attempt,outcome);

CREATE INDEX IF NOT EXISTS axis_execution_jobs_lease_idx ON axis_execution_jobs(tenant_id,lease_expires_at) WHERE status='leased';


ALTER TABLE axis_execution_outbox
 ADD COLUMN IF NOT EXISTS lease_owner TEXT,
 ADD COLUMN IF NOT EXISTS lease_expires_at TIMESTAMPTZ,
 ADD COLUMN IF NOT EXISTS next_attempt_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 ADD COLUMN IF NOT EXISTS last_error_code TEXT;
CREATE INDEX IF NOT EXISTS axis_execution_outbox_claim_idx
 ON axis_execution_outbox(tenant_id,next_attempt_at,created_at)
 WHERE published_at IS NULL;

-- Idempotent audit event key makes replay of the same message/event safe.
ALTER TABLE axis_tenant_audit_events ADD COLUMN IF NOT EXISTS event_key TEXT;
UPDATE axis_tenant_audit_events SET event_key='legacy:'||id::text WHERE event_key IS NULL;
ALTER TABLE axis_tenant_audit_events ALTER COLUMN event_key SET NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS axis_tenant_audit_event_key_uq ON axis_tenant_audit_events(tenant_id,event_key);

-- Audit-chain trigger remains the only sequence/hash writer. Event key is caller-supplied
-- idempotency metadata and is included in the hash material through event_payload.

COMMIT;
) NOT VALID;
ALTER TABLE axis_execution_inbox ADD CONSTRAINT axis_execution_inbox_tenant_fk
 FOREIGN KEY (tenant_id) REFERENCES axis_tenants(id) ON DELETE RESTRICT NOT VALID;

CREATE UNIQUE INDEX IF NOT EXISTS axis_execution_jobs_tenant_message_uq ON axis_execution_jobs(tenant_id,message_id);
ALTER TABLE axis_execution_jobs ADD CONSTRAINT axis_execution_jobs_tenant_id_id_uq UNIQUE (tenant_id,id);

-- Enforce tenant-consistent foreign keys; remove single-column FKs created by migration 001.
ALTER TABLE axis_execution_outbox DROP CONSTRAINT IF EXISTS axis_execution_outbox_job_id_fkey;
ALTER TABLE axis_execution_outbox ADD CONSTRAINT axis_execution_outbox_tenant_job_fk
 FOREIGN KEY (tenant_id,job_id) REFERENCES axis_execution_jobs(tenant_id,id) ON DELETE RESTRICT;
ALTER TABLE axis_execution_attempts DROP CONSTRAINT IF EXISTS axis_execution_attempts_job_id_fkey;
ALTER TABLE axis_execution_attempts ADD CONSTRAINT axis_execution_attempts_tenant_job_fk
 FOREIGN KEY (tenant_id,job_id) REFERENCES axis_execution_jobs(tenant_id,id) ON DELETE RESTRICT;
ALTER TABLE axis_execution_dead_letters DROP CONSTRAINT IF EXISTS axis_execution_dead_letters_job_id_fkey;
ALTER TABLE axis_execution_dead_letters ADD CONSTRAINT axis_execution_dead_letters_tenant_job_fk
 FOREIGN KEY (tenant_id,job_id) REFERENCES axis_execution_jobs(tenant_id,id) ON DELETE RESTRICT;

ALTER TABLE axis_execution_inbox ADD COLUMN IF NOT EXISTS lease_expires_at TIMESTAMPTZ;
ALTER TABLE axis_execution_attempts DROP CONSTRAINT IF EXISTS axis_execution_attempts_tenant_id_job_id_attempt_key;
ALTER TABLE axis_execution_attempts ADD CONSTRAINT axis_execution_attempts_tenant_job_attempt_outcome_uq
 UNIQUE (tenant_id,job_id,attempt,outcome);

CREATE INDEX IF NOT EXISTS axis_execution_jobs_lease_idx ON axis_execution_jobs(tenant_id,lease_expires_at) WHERE status='leased';


ALTER TABLE axis_execution_outbox
 ADD COLUMN IF NOT EXISTS lease_owner TEXT,
 ADD COLUMN IF NOT EXISTS lease_expires_at TIMESTAMPTZ,
 ADD COLUMN IF NOT EXISTS next_attempt_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 ADD COLUMN IF NOT EXISTS last_error_code TEXT;
CREATE INDEX IF NOT EXISTS axis_execution_outbox_claim_idx
 ON axis_execution_outbox(tenant_id,next_attempt_at,created_at)
 WHERE published_at IS NULL;

-- Idempotent audit event key makes replay of the same message/event safe.
ALTER TABLE axis_tenant_audit_events ADD COLUMN IF NOT EXISTS event_key TEXT;
UPDATE axis_tenant_audit_events SET event_key='legacy:'||id::text WHERE event_key IS NULL;
ALTER TABLE axis_tenant_audit_events ALTER COLUMN event_key SET NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS axis_tenant_audit_event_key_uq ON axis_tenant_audit_events(tenant_id,event_key);

-- Audit-chain trigger remains the only sequence/hash writer. Event key is caller-supplied
-- idempotency metadata and is included in the hash material through event_payload.

COMMIT;
