\set ON_ERROR_STOP on
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE ROLE axis_skills_app NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE axis_skills_owner NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE axis_gcti_writer NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE OR REPLACE FUNCTION axis_current_tenant_id()
RETURNS uuid LANGUAGE sql STABLE AS $$ SELECT nullif(current_setting('axis.tenant_id',true),'')::uuid $$;
CREATE OR REPLACE FUNCTION axis_current_actor_id()
RETURNS uuid LANGUAGE sql STABLE AS $$ SELECT nullif(current_setting('axis.actor_id',true),'')::uuid $$;
GRANT USAGE ON SCHEMA public TO axis_skills_app,axis_gcti_writer;
\i services/skills_registry/migrations/004_skill_registry.sql
\i services/skills_registry/migrations/005_gcti_quota_evidence.sql
GRANT SELECT ON axis_skill_quota_budgets,axis_skill_quota_reservations,axis_gcti_policy_decisions TO axis_skills_app;
GRANT SELECT,INSERT ON axis_gcti_policy_decisions TO axis_gcti_writer;
GRANT EXECUTE ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid) TO axis_skills_app;
GRANT EXECUTE ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) TO axis_skills_app;
INSERT INTO axis_skill_quota_budgets(tenant_id,actor_id,currency,quota_limit_minor)
VALUES
 ('11111111-1111-4111-8111-111111111111','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','GBP',700),
 ('22222222-2222-4222-8222-222222222222','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','GBP',500),
 ('11111111-1111-4111-8111-111111111111','cccccccc-cccc-4ccc-8ccc-cccccccccccc','GBP',100);
INSERT INTO axis_gcti_policy_decisions
 (decision_id,tenant_id,actor_id,skill_id,skill_version,input_sha256,policy_version,decision,reason_codes)
VALUES
 ('aaaaaaaa-0000-4000-8000-000000000001','11111111-1111-4111-8111-111111111111','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','axis.concurrent','1.0.0',repeat('a',64),'stress-v1','allow','[]'),
 ('bbbbbbbb-0000-4000-8000-000000000002','22222222-2222-4222-8222-222222222222','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','axis.concurrent','1.0.0',repeat('a',64),'stress-v1','allow','[]'),
 ('cccccccc-0000-4000-8000-000000000003','11111111-1111-4111-8111-111111111111','cccccccc-cccc-4ccc-8ccc-cccccccccccc','axis.concurrent','1.0.0',repeat('a',64),'stress-v1','allow','[]');

-- Inject a deterministic insert failure to prove the budget update rolls back.
CREATE OR REPLACE FUNCTION axis_test_fail_quota_insert()
RETURNS trigger LANGUAGE plpgsql AS $axis$
BEGIN
  IF NEW.idempotency_key='rollback-check-001' THEN
    RAISE EXCEPTION 'AXIS_TEST_FORCED_INSERT_FAILURE';
  END IF;
  RETURN NEW;
END;
$axis$;
CREATE TRIGGER axis_test_quota_insert_failure
  BEFORE INSERT ON axis_skill_quota_reservations
  FOR EACH ROW EXECUTE FUNCTION axis_test_fail_quota_insert();
