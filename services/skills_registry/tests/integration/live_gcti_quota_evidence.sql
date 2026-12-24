\set ON_ERROR_STOP on
CREATE EXTENSION IF NOT EXISTS pgcrypto;
-- CI-only trusted-context shim. Production uses signed identity context and KMS keys.
CREATE ROLE axis_skills_app NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE axis_skills_owner NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE axis_gcti_writer NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE axis_skills_recovery_worker NOLOGIN NOSUPERUSER NOBYPASSRLS;

CREATE OR REPLACE FUNCTION axis_current_tenant_id()
RETURNS uuid LANGUAGE sql STABLE AS $$
 SELECT nullif(current_setting('axis.tenant_id', true), '')::uuid
$$;
CREATE OR REPLACE FUNCTION axis_current_actor_id()
RETURNS uuid LANGUAGE sql STABLE AS $$
 SELECT nullif(current_setting('axis.actor_id', true), '')::uuid
$$;

GRANT USAGE ON SCHEMA public TO axis_skills_app;
GRANT USAGE ON SCHEMA public TO axis_gcti_writer,axis_skills_recovery_worker;
\i services/skills_registry/migrations/004_skill_registry.sql
\i services/skills_registry/migrations/005_gcti_quota_evidence.sql
\i services/skills_registry/migrations/006_execution_recovery.sql
\i services/skills_registry/migrations/007_skill_catalogue_index.sql

GRANT SELECT, INSERT ON axis_skill_registry_versions TO axis_skills_app;
GRANT SELECT ON axis_gcti_policy_decisions TO axis_skills_app;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_gcti_writer;
GRANT SELECT, INSERT, UPDATE, DELETE ON axis_skill_execution_evidence TO axis_skills_app;
GRANT SELECT ON axis_skill_quota_budgets, axis_skill_quota_reservations TO axis_skills_app;
GRANT EXECUTE ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid) TO axis_skills_app;
GRANT EXECUTE ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) TO axis_skills_app;
GRANT EXECUTE ON FUNCTION axis_skill_recovery_register(uuid,varchar) TO axis_skills_app;
GRANT EXECUTE ON FUNCTION axis_skill_recovery_claim(uuid,uuid,integer) TO axis_skills_recovery_worker;
GRANT EXECUTE ON FUNCTION axis_skill_recovery_finalize(uuid,uuid,varchar,bigint,character,varchar,varchar) TO axis_skills_recovery_worker;

-- Seed quota as the database administrator; application roles cannot change limits.
INSERT INTO axis_skill_quota_budgets(tenant_id,actor_id,currency,quota_limit_minor)
VALUES ('11111111-1111-4111-8111-111111111111',
        'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','GBP',1000);

SET ROLE axis_skills_app;
SELECT set_config('axis.tenant_id','11111111-1111-4111-8111-111111111111',false);
SELECT set_config('axis.actor_id','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',false);

INSERT INTO axis_skill_registry_versions
 (tenant_id,skill_id,skill_version,manifest_version,manifest_json,manifest_sha256,
  package_sha256,source_commit,lifecycle_status,created_by)
VALUES
 ('11111111-1111-4111-8111-111111111111','axis.live.test','1.0.0','1.0.0',
  '{"skill":{"id":"axis.live.test","version":"1.0.0"}}'::jsonb,
  repeat('1',64),repeat('2',64),repeat('3',40),'draft',
  'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');

DO $$
BEGIN
 IF (SELECT count(*) FROM axis_skill_registry_versions) <> 1 THEN
   RAISE EXCEPTION 'tenant A registry read failed';
 END IF;
END $$;

RESET ROLE;
SET ROLE axis_gcti_writer;
INSERT INTO axis_gcti_policy_decisions
 (tenant_id,actor_id,skill_id,skill_version,input_sha256,policy_version,decision,reason_codes)
VALUES
 ('11111111-1111-4111-8111-111111111111','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',
  'axis.demo.skill','1.0.0',repeat('a',64),'gcti-test-v1','allow','[]')
RETURNING decision_id AS policy_decision_id \gset

RESET ROLE;
SET ROLE axis_skills_app;
SELECT reservation_id AS first_reservation_id
 FROM axis_skill_quota_reserve('axis.demo.skill','1.0.0','idem-live-000001',
      repeat('a',64),300,'GBP',:'policy_decision_id'::uuid)
 WHERE reservation_status='reserved' \gset

DO $$
DECLARE v_reserved bigint; v_spent bigint;
BEGIN
 SELECT reserved_minor,spent_minor INTO v_reserved,v_spent FROM axis_skill_quota_budgets
  WHERE tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id() AND currency='GBP';
 IF v_reserved<>300 OR v_spent<>0 THEN RAISE EXCEPTION 'reservation accounting incorrect'; END IF;
END $$;

-- Same request replays the existing reservation without double-reserving.
DO $$
DECLARE v_id uuid; v_status text; v_reserved bigint;
BEGIN
 SELECT reservation_id,reservation_status INTO v_id,v_status
 FROM axis_skill_quota_reserve('axis.demo.skill','1.0.0','idem-live-000001',
      repeat('a',64),300,'GBP',NULL);
 IF v_id IS NULL OR v_status<>'replay:reserved' THEN RAISE EXCEPTION 'idempotent replay failed'; END IF;
 SELECT reserved_minor INTO v_reserved FROM axis_skill_quota_budgets
  WHERE tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id() AND currency='GBP';
 IF v_reserved<>300 THEN RAISE EXCEPTION 'idempotent replay double charged'; END IF;
END $$;

-- Same key with a different payload must not reserve quota.
DO $$
DECLARE v_id uuid; v_status text;
BEGIN
 SELECT reservation_id,reservation_status INTO v_id,v_status
 FROM axis_skill_quota_reserve('axis.demo.skill','1.0.0','idem-live-000001',
      repeat('b',64),300,'GBP',NULL);
 IF v_id IS NOT NULL OR v_status<>'idempotency_conflict' THEN
   RAISE EXCEPTION 'idempotency conflict not blocked';
 END IF;
END $$;

-- A reservation exceeding remaining quota must be rejected.
DO $$
DECLARE v_id uuid; v_status text;
BEGIN
 SELECT reservation_id,reservation_status INTO v_id,v_status
 FROM axis_skill_quota_reserve('axis.demo.skill','1.0.0','idem-live-000002',
      repeat('a',64),800,'GBP',(SELECT decision_id FROM axis_gcti_policy_decisions WHERE input_sha256=repeat('a',64) LIMIT 1));
 IF v_id IS NOT NULL OR v_status<>'quota_exceeded' THEN
   RAISE EXCEPTION 'quota overrun not blocked';
 END IF;
END $$;

SELECT axis_skill_quota_settle(:'first_reservation_id'::uuid,'settled',250);
DO $$
DECLARE v_reserved bigint; v_spent bigint; v_id uuid;
BEGIN
 SELECT reserved_minor,spent_minor INTO v_reserved,v_spent FROM axis_skill_quota_budgets
  WHERE tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id() AND currency='GBP';
 IF v_reserved<>0 OR v_spent<>250 THEN RAISE EXCEPTION 'settlement accounting incorrect'; END IF;
 SELECT reservation_id INTO v_id FROM axis_skill_quota_reservations
  WHERE idempotency_key='idem-live-000001';
 IF axis_skill_quota_settle(v_id,'settled',250)<>'idempotent_replay' THEN
   RAISE EXCEPTION 'settlement replay failed';
 END IF;
END $$;

-- Atomicity: a failed recovery registration rolls back the quota reservation
-- and budget increment in the same transaction.
DO $$
DECLARE
 v_reservation uuid;
 v_count integer;
 v_before_reserved bigint;
 v_after_reserved bigint;
BEGIN
 SELECT reserved_minor INTO v_before_reserved
  FROM axis_skill_quota_budgets
  WHERE tenant_id=axis_current_tenant_id()
    AND actor_id=axis_current_actor_id() AND currency='GBP';
 BEGIN
  SELECT reservation_id INTO v_reservation
   FROM axis_skill_quota_reserve('axis.demo.skill','1.0.0',
        'recovery-atomic-rollback-0001',repeat('a',64),25,'GBP',
        (SELECT decision_id FROM axis_gcti_policy_decisions
          WHERE tenant_id=axis_current_tenant_id()
            AND actor_id=axis_current_actor_id()
            AND skill_id='axis.demo.skill'
            AND input_sha256=repeat('a',64) AND decision='allow'
          ORDER BY decided_at DESC LIMIT 1))
   WHERE reservation_status='reserved';
  PERFORM axis_skill_recovery_register(v_reservation,
        'different-rollback-key-0001');
  RAISE EXCEPTION 'expected recovery registration failure did not occur';
 EXCEPTION WHEN raise_exception THEN
  IF SQLERRM='expected recovery registration failure did not occur' THEN RAISE; END IF;
 END;
 SELECT count(*) INTO v_count FROM axis_skill_quota_reservations
  WHERE tenant_id=axis_current_tenant_id()
    AND actor_id=axis_current_actor_id()
    AND idempotency_key='recovery-atomic-rollback-0001';
 SELECT reserved_minor INTO v_after_reserved FROM axis_skill_quota_budgets
  WHERE tenant_id=axis_current_tenant_id()
    AND actor_id=axis_current_actor_id() AND currency='GBP';
 IF v_count<>0 OR v_after_reserved<>v_before_reserved THEN
   RAISE EXCEPTION 'quota and recovery registration did not roll back atomically';
 END IF;
END $$;

-- Durable execution recovery: register before dispatch, lease once, and reconcile
-- only from a verified runtime receipt. The test worker is deterministic CI-only.
-- Reservation and recovery case must commit or roll back together.
BEGIN;
SELECT reservation_id AS recovery_reservation_id
 FROM axis_skill_quota_reserve('axis.demo.skill','1.0.0','recovery-success-0001',
      repeat('a',64),100,'GBP',:'policy_decision_id'::uuid)
 WHERE reservation_status='reserved' \gset
SELECT axis_skill_recovery_register(:'recovery_reservation_id'::uuid,
       'recovery-success-0001') AS recovery_case_id \gset
COMMIT;
DO $$
DECLARE v_reservation_id uuid;
BEGIN
 SELECT reservation_id INTO v_reservation_id
 FROM axis_skill_quota_reservations
 WHERE idempotency_key='recovery-success-0001';
 IF v_reservation_id IS NULL THEN RAISE EXCEPTION 'recovery reservation missing'; END IF;
 BEGIN
  PERFORM * FROM axis_skill_recovery_claim(
    v_reservation_id,
    '55555555-5555-4555-8555-555555555555'::uuid,60);
  RAISE EXCEPTION 'application role unexpectedly claimed recovery';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
END $$;
RESET ROLE;
SET ROLE axis_skills_recovery_worker;
SELECT recovery_id AS recovery_lease_id
 FROM axis_skill_recovery_claim(:'recovery_reservation_id'::uuid,
      '55555555-5555-4555-8555-555555555555'::uuid,60)
 WHERE recovery_status='leased' \gset
SELECT set_config('axis.test.recovery_reservation_id', :'recovery_reservation_id', false);
DO $$
DECLARE v_status text;
BEGIN
 SELECT recovery_status INTO v_status
 FROM axis_skill_recovery_claim(
   current_setting('axis.test.recovery_reservation_id')::uuid,
   '66666666-6666-4666-8666-666666666666'::uuid,60);
 IF v_status<>'busy' THEN RAISE EXCEPTION 'active recovery lease was not fenced'; END IF;
END $$;
SELECT axis_skill_recovery_finalize(:'recovery_reservation_id'::uuid,
  '55555555-5555-4555-8555-555555555555'::uuid,'succeeded',80,
  repeat('e',64),'runtime-op-001',NULL);
RESET ROLE;
DO $$
DECLARE v_recovery text; v_reservation text; v_reserved bigint; v_spent bigint;
BEGIN
 SELECT status INTO v_recovery FROM axis_skill_execution_recovery
  WHERE idempotency_key='recovery-success-0001';
 SELECT status INTO v_reservation FROM axis_skill_quota_reservations
  WHERE idempotency_key='recovery-success-0001';
 SELECT reserved_minor,spent_minor INTO v_reserved,v_spent
  FROM axis_skill_quota_budgets
  WHERE tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id() AND currency='GBP';
 IF v_recovery<>'settled' OR v_reservation<>'settled'
    OR v_reserved<>0 OR v_spent<>330 THEN
   RAISE EXCEPTION 'verified recovery settlement/accounting mismatch';
 END IF;
END $$;
RESET ROLE;
SET ROLE axis_skills_app;

-- Unknown runtime outcome is never re-dispatched or auto-charged: it is fenced
-- for manual review and its reservation remains visible as reserved.
BEGIN;
SELECT reservation_id AS recovery_unknown_reservation_id
 FROM axis_skill_quota_reserve('axis.demo.skill','1.0.0','recovery-unknown-0001',
      repeat('a',64),50,'GBP',:'policy_decision_id'::uuid)
 WHERE reservation_status='reserved' \gset
SELECT axis_skill_recovery_register(:'recovery_unknown_reservation_id'::uuid,
       'recovery-unknown-0001');
COMMIT;
RESET ROLE;
SET ROLE axis_skills_recovery_worker;
SELECT recovery_id AS recovery_unknown_lease_id
 FROM axis_skill_recovery_claim(:'recovery_unknown_reservation_id'::uuid,
      '55555555-5555-4555-8555-555555555555'::uuid,60)
 WHERE recovery_status='leased' \gset
SELECT axis_skill_recovery_finalize(:'recovery_unknown_reservation_id'::uuid,
  '55555555-5555-4555-8555-555555555555'::uuid,'unknown',0,
  NULL,NULL,'runtime_lookup_timeout');
RESET ROLE;
DO $$
DECLARE v_recovery text; v_reservation text; v_reserved bigint;
BEGIN
 SELECT status INTO v_recovery FROM axis_skill_execution_recovery
  WHERE idempotency_key='recovery-unknown-0001';
 SELECT status INTO v_reservation FROM axis_skill_quota_reservations
  WHERE idempotency_key='recovery-unknown-0001';
 SELECT reserved_minor INTO v_reserved FROM axis_skill_quota_budgets
  WHERE tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id() AND currency='GBP';
 IF v_recovery<>'needs_review' OR v_reservation<>'reserved' OR v_reserved<>50 THEN
   RAISE EXCEPTION 'unknown runtime outcome was not safely fenced for review';
 END IF;
END $$;

-- Expired/crashed worker attempts are bounded and eventually enter review.
RESET ROLE;
SET ROLE axis_skills_app;
SELECT reservation_id AS recovery_retry_reservation_id
 FROM axis_skill_quota_reserve('axis.demo.skill','1.0.0','recovery-retry-0001',
      repeat('a',64),40,'GBP',:'policy_decision_id'::uuid)
 WHERE reservation_status='reserved' \gset
SELECT axis_skill_recovery_register(:'recovery_retry_reservation_id'::uuid,
       'recovery-retry-0001');
RESET ROLE;
UPDATE axis_skill_execution_recovery SET attempt_count=8
 WHERE reservation_id=:'recovery_retry_reservation_id'::uuid;
SET ROLE axis_skills_recovery_worker;
SELECT recovery_status
 FROM axis_skill_recovery_claim(:'recovery_retry_reservation_id'::uuid,
      '55555555-5555-4555-8555-555555555555'::uuid,60);
DO $$
BEGIN
 IF (SELECT status FROM axis_skill_execution_recovery
      WHERE idempotency_key='recovery-retry-0001') <> 'needs_review' THEN
   RAISE EXCEPTION 'recovery attempt limit did not fence case';
 END IF;
END $$;

-- Same-tenant different-actor isolation for the recovery worker.
SELECT set_config('axis.actor_id','99999999-9999-4999-8999-999999999999',false);
DO $$
BEGIN
 IF (SELECT count(*) FROM axis_skill_execution_recovery)<>0 THEN
   RAISE EXCEPTION 'recovery actor isolation failed';
 END IF;
 IF (SELECT count(*) FROM axis_skill_execution_recovery_events)<>0 THEN
   RAISE EXCEPTION 'recovery event actor isolation failed';
 END IF;
END $$;
SELECT set_config('axis.actor_id','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',false);

-- Recovery event ledger is append-only.
RESET ROLE;
DO $$
BEGIN
 BEGIN
  UPDATE axis_skill_execution_recovery_events SET event_type='tampered'
   WHERE event_type='recovery.claimed';
  RAISE EXCEPTION 'recovery evidence mutation unexpectedly succeeded';
 EXCEPTION WHEN raise_exception THEN
  IF SQLERRM='recovery evidence mutation unexpectedly succeeded' THEN RAISE; END IF;
 END;
END $$;

SET ROLE axis_skills_app;

INSERT INTO axis_skill_execution_evidence
 (tenant_id,actor_id,reservation_id,event_type,payload_json,payload_sha256,event_key)
VALUES
 (axis_current_tenant_id(),axis_current_actor_id(),:'first_reservation_id'::uuid,
  'skills.execution.settled','{"source":"live-postgres-ci"}',repeat('d',64),repeat('f',64));

-- Append-only trigger must reject mutation even when UPDATE privilege exists.
DO $$
BEGIN
 BEGIN
  UPDATE axis_skill_execution_evidence SET event_type='tampered'
   WHERE event_type='skills.execution.settled';
  RAISE EXCEPTION 'evidence mutation unexpectedly succeeded';
 EXCEPTION WHEN raise_exception THEN
  IF SQLERRM='evidence mutation unexpectedly succeeded' THEN RAISE; END IF;
 END;
END $$;

-- Tenant B sees no tenant A data and cannot write into tenant A's scope.
SELECT set_config('axis.tenant_id','22222222-2222-4222-8222-222222222222',false);
SELECT set_config('axis.actor_id','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb',false);
DO $$
BEGIN
 IF (SELECT count(*) FROM axis_skill_registry_versions)<>0 THEN RAISE EXCEPTION 'registry RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_skill_quota_budgets)<>0 THEN RAISE EXCEPTION 'budget RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_skill_quota_reservations)<>0 THEN RAISE EXCEPTION 'reservation RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_gcti_policy_decisions)<>0 THEN RAISE EXCEPTION 'policy RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_skill_execution_evidence)<>0 THEN RAISE EXCEPTION 'evidence RLS isolation failed'; END IF;
 
END $$;
DO $$
BEGIN
 BEGIN
  INSERT INTO axis_skill_execution_evidence
   (tenant_id,actor_id,event_type,payload_json,payload_sha256,event_key)
  VALUES ('11111111-1111-4111-8111-111111111111',
          'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','cross.tenant.write','{}',repeat('e',64),repeat('a',64));
  RAISE EXCEPTION 'cross-tenant insert unexpectedly succeeded';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
END $$;

RESET ROLE;
SET ROLE axis_skills_recovery_worker;
DO $$
BEGIN
 IF (SELECT count(*) FROM axis_skill_execution_recovery)<>0 THEN
   RAISE EXCEPTION 'recovery RLS isolation failed for worker';
 END IF;
 IF (SELECT count(*) FROM axis_skill_execution_recovery_events)<>0 THEN
   RAISE EXCEPTION 'recovery event RLS isolation failed for worker';
 END IF;
END $$;
RESET ROLE;
DO $$
DECLARE t text;
BEGIN
 FOREACH t IN ARRAY ARRAY[
  'axis_skill_registry_versions','axis_skill_quota_budgets',
  'axis_gcti_policy_decisions','axis_skill_quota_reservations',
  'axis_skill_execution_evidence','axis_skill_execution_recovery',
  'axis_skill_execution_recovery_events'
 ] LOOP
  IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid=to_regclass(t)) THEN
   RAISE EXCEPTION 'FORCE RLS missing on %',t;
  END IF;
 END LOOP;
 IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_skills_app') THEN
  RAISE EXCEPTION 'application role must not bypass RLS';
 END IF;
 IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_skills_owner') THEN
  RAISE EXCEPTION 'quota function owner must not bypass RLS';
 END IF;
 IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_gcti_writer') THEN
  RAISE EXCEPTION 'GCTI writer must not bypass RLS';
 END IF;
 IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_skills_recovery_worker') THEN
  RAISE EXCEPTION 'recovery worker must not bypass RLS';
 END IF;
END $$;
\echo 'LIVE SKILLS REGISTRY, GCTI, QUOTA, EVIDENCE, EXECUTION RECOVERY, IDEMPOTENCY AND TENANT-RLS TESTS PASSED'
