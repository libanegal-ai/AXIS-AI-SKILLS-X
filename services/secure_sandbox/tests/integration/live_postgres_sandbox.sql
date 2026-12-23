 \set ON_ERROR_STOP on
CREATE ROLE axis_sandbox_app NOLOGIN;
CREATE OR REPLACE FUNCTION axis_current_tenant_id()
RETURNS uuid LANGUAGE sql STABLE AS $$
  SELECT nullif(current_setting('axis.tenant_id', true), '')::uuid
$$;
GRANT USAGE ON SCHEMA public TO axis_sandbox_app;
\i services/secure_sandbox/migrations/005_sandbox_jobs.sql
\i services/secure_sandbox/migrations/006_execution_controller.sql
\i services/secure_sandbox/migrations/007_durable_backend_container_identity.sql
\i services/secure_sandbox/migrations/008_backend_worker_leases.sql
GRANT SELECT, INSERT, UPDATE ON axis_sandbox_jobs TO axis_sandbox_app;
GRANT SELECT, INSERT, UPDATE ON axis_sandbox_dispatch_outbox TO axis_sandbox_app;
GRANT SELECT, INSERT, UPDATE ON axis_sandbox_backend_executions TO axis_sandbox_app;
SET ROLE axis_sandbox_app;
SELECT set_config('axis.tenant_id', '11111111-1111-4111-8111-111111111111', false);
INSERT INTO axis_sandbox_jobs
  (tenant_id,idempotency_key,actor_id,skill_id,skill_version,input_sha256,package_sha256,status)
VALUES
  ('11111111-1111-4111-8111-111111111111','live-pg-job-0001',
   'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','axis.integration','0.1.0',
   repeat('a',64),repeat('b',64),'running')
RETURNING job_id AS live_job_id \gset
INSERT INTO axis_sandbox_dispatch_outbox
  (tenant_id,job_id,event_type,payload_json)
VALUES
  ('11111111-1111-4111-8111-111111111111', :'live_job_id',
   'sandbox.execution.dispatch','{"test":"postgres-live"}');
INSERT INTO axis_sandbox_backend_executions
  (tenant_id,job_id,backend_execution_id,status,execution_spec_sha256)
VALUES
  ('11111111-1111-4111-8111-111111111111', :'live_job_id',
   'axis-live-pg-exec-0001','accepted',repeat('c',64));
UPDATE axis_sandbox_backend_executions
SET container_id='axis-live-pg-container-0001',
    worker_attempts=worker_attempts+1,
    worker_lease_until=now()+interval '1 minute'
WHERE tenant_id='11111111-1111-4111-8111-111111111111'
  AND job_id=:'live_job_id';
DO $$
BEGIN
  IF (SELECT count(*) FROM axis_sandbox_jobs) <> 1 THEN RAISE EXCEPTION 'tenant A job read failed'; END IF;
  IF (SELECT count(*) FROM axis_sandbox_dispatch_outbox) <> 1 THEN RAISE EXCEPTION 'tenant A outbox read failed'; END IF;
  IF (SELECT count(*) FROM axis_sandbox_backend_executions) <> 1 THEN RAISE EXCEPTION 'tenant A backend read failed'; END IF;
END $$;
SELECT set_config('axis.tenant_id', '22222222-2222-4222-8222-222222222222', false);
DO $$
BEGIN
  IF (SELECT count(*) FROM axis_sandbox_jobs) <> 0 THEN RAISE EXCEPTION 'RLS jobs isolation failed'; END IF;
  IF (SELECT count(*) FROM axis_sandbox_dispatch_outbox) <> 0 THEN RAISE EXCEPTION 'RLS outbox isolation failed'; END IF;
  IF (SELECT count(*) FROM axis_sandbox_backend_executions) <> 0 THEN RAISE EXCEPTION 'RLS backend isolation failed'; END IF;
END $$;
RESET ROLE;
DO $$
BEGIN
  IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid='axis_sandbox_jobs'::regclass) THEN RAISE EXCEPTION 'jobs FORCE RLS missing'; END IF;
  IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid='axis_sandbox_dispatch_outbox'::regclass) THEN RAISE EXCEPTION 'outbox FORCE RLS missing'; END IF;
  IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid='axis_sandbox_backend_executions'::regclass) THEN RAISE EXCEPTION 'backend FORCE RLS missing'; END IF;
  IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_sandbox_app') THEN RAISE EXCEPTION 'application role must not bypass RLS'; END IF;
END $$;
\echo 'LIVE POSTGRES MIGRATION, CONSTRAINT, ROLE AND TENANT-RLS TESTS PASSED'
