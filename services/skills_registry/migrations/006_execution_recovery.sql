-- AXIS execution recovery ledger and lease-fenced reconciliation.
-- Apply after 005_gcti_quota_evidence.sql. Pre-provision axis_skills_owner and
-- axis_skills_recovery_worker as NOLOGIN, NOSUPERUSER, NOBYPASSRLS roles.
-- The worker role alone may claim/finalize cases; no recovery path re-dispatches work.
CREATE EXTENSION IF NOT EXISTS pgcrypto;
BEGIN;

CREATE TABLE IF NOT EXISTS axis_skill_execution_recovery (
  recovery_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  actor_id uuid NOT NULL,
  reservation_id uuid NOT NULL UNIQUE
    REFERENCES axis_skill_quota_reservations(reservation_id),
  idempotency_key varchar(128) NOT NULL,
  status varchar(16) NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending','leased','needs_review','settled')),
  lease_owner uuid,
  lease_expires_at timestamptz,
  attempt_count integer NOT NULL DEFAULT 0 CHECK (attempt_count >= 0),
  runtime_status varchar(16)
    CHECK (runtime_status IS NULL OR runtime_status IN ('succeeded','failed','unknown')),
  execution_id varchar(256),
  actual_cost_minor bigint CHECK (actual_cost_minor IS NULL OR actual_cost_minor >= 0),
  result_sha256 char(64)
    CHECK (result_sha256 IS NULL OR result_sha256 ~ '^[a-f0-9]{64}$'),
  last_error_code varchar(96),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  settled_at timestamptz,
  UNIQUE (tenant_id, actor_id, idempotency_key),
  CHECK ((status='leased') = (lease_owner IS NOT NULL AND lease_expires_at IS NOT NULL)),
  CHECK ((status='settled') = (settled_at IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS axis_skill_execution_recovery_events (
  event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  actor_id uuid NOT NULL,
  recovery_id uuid NOT NULL REFERENCES axis_skill_execution_recovery(recovery_id),
  event_type varchar(64) NOT NULL,
  payload_json jsonb NOT NULL,
  payload_sha256 char(64) NOT NULL CHECK (payload_sha256 ~ '^[a-f0-9]{64}$'),
  occurred_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS axis_skill_recovery_pending_idx
  ON axis_skill_execution_recovery(tenant_id, actor_id, status, lease_expires_at);

DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'axis_skill_execution_recovery',
    'axis_skill_execution_recovery_events'
  ] LOOP
    EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', t);
    EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY', t);
    EXECUTE format('DROP POLICY IF EXISTS %I ON %I', t || '_tenant_policy', t);
    EXECUTE format(
      'CREATE POLICY %I ON %I USING (tenant_id = axis_current_tenant_id()) WITH CHECK (tenant_id = axis_current_tenant_id())',
      t || '_tenant_policy', t
    );
  END LOOP;
END $$;

-- Recovery data is narrower than tenant-wide: workers can see only the
-- authenticated actor's cases and events within the active tenant.
DROP POLICY IF EXISTS axis_skill_execution_recovery_tenant_policy
  ON axis_skill_execution_recovery;
CREATE POLICY axis_skill_execution_recovery_tenant_policy
  ON axis_skill_execution_recovery
  USING (tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id())
  WITH CHECK (tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id());
DROP POLICY IF EXISTS axis_skill_execution_recovery_events_tenant_policy
  ON axis_skill_execution_recovery_events;
CREATE POLICY axis_skill_execution_recovery_events_tenant_policy
  ON axis_skill_execution_recovery_events
  USING (tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id())
  WITH CHECK (tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id());

CREATE OR REPLACE FUNCTION axis_skill_recovery_event_immutable()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'AXIS recovery events are append-only';
END;
$$;
DROP TRIGGER IF EXISTS axis_skill_recovery_events_no_mutation
  ON axis_skill_execution_recovery_events;
CREATE TRIGGER axis_skill_recovery_events_no_mutation
  BEFORE UPDATE OR DELETE ON axis_skill_execution_recovery_events
  FOR EACH ROW EXECUTE FUNCTION axis_skill_recovery_event_immutable();

CREATE OR REPLACE FUNCTION axis_skill_recovery_append_event(
  p_recovery_id uuid, p_event_type varchar, p_payload jsonb
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER
SET search_path = public, pg_temp AS $$
DECLARE v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_body text := p_payload::text;
BEGIN
  INSERT INTO axis_skill_execution_recovery_events
    (tenant_id,actor_id,recovery_id,event_type,payload_json,payload_sha256)
  VALUES
    (v_tenant,v_actor,p_recovery_id,p_event_type,p_payload,
     encode(digest(v_body,'sha256'),'hex'));
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_recovery_register(
  p_reservation_id uuid, p_idempotency_key varchar
) RETURNS uuid LANGUAGE plpgsql SECURITY DEFINER
SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_recovery axis_skill_execution_recovery%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL OR p_reservation_id IS NULL
     OR p_idempotency_key IS NULL OR length(p_idempotency_key)<8 THEN
    RAISE EXCEPTION 'trusted identity and recovery registration fields required';
  END IF;
  IF NOT EXISTS (
    SELECT 1 FROM axis_skill_quota_reservations r
    WHERE r.reservation_id=p_reservation_id AND r.tenant_id=v_tenant
      AND r.actor_id=v_actor AND r.idempotency_key=p_idempotency_key
      AND r.status='reserved'
  ) THEN
    RAISE EXCEPTION 'matching active quota reservation required';
  END IF;
  INSERT INTO axis_skill_execution_recovery
    (tenant_id,actor_id,reservation_id,idempotency_key)
  VALUES (v_tenant,v_actor,p_reservation_id,p_idempotency_key)
  ON CONFLICT (tenant_id,actor_id,idempotency_key) DO NOTHING;
  SELECT * INTO v_recovery FROM axis_skill_execution_recovery
    WHERE tenant_id=v_tenant AND actor_id=v_actor
      AND idempotency_key=p_idempotency_key FOR UPDATE;
  IF v_recovery.reservation_id<>p_reservation_id THEN
    RAISE EXCEPTION 'recovery idempotency key conflict';
  END IF;
  RETURN v_recovery.recovery_id;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_recovery_claim(
  p_reservation_id uuid, p_worker_id uuid, p_lease_seconds integer
) RETURNS TABLE(recovery_id uuid, recovery_status text, attempts integer)
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_case axis_skill_execution_recovery%ROWTYPE;
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL OR p_worker_id IS NULL
     OR p_lease_seconds IS NULL OR p_lease_seconds<5 OR p_lease_seconds>900 THEN
    RAISE EXCEPTION 'invalid recovery claim context';
  END IF;
  SELECT * INTO v_case FROM axis_skill_execution_recovery
   WHERE tenant_id=v_tenant AND actor_id=v_actor
     AND reservation_id=p_reservation_id FOR UPDATE;
  IF NOT FOUND THEN
    RETURN QUERY SELECT NULL::uuid,'not_found'::text,0;
    RETURN;
  END IF;
  IF v_case.status='settled' OR v_case.status='needs_review' THEN
    RETURN QUERY SELECT v_case.recovery_id,v_case.status,v_case.attempt_count;
    RETURN;
  END IF;
  -- If normal execution already settled/cancelled the quota reservation, close
  -- the recovery case without consulting or dispatching to the runtime.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  IF FOUND AND v_res.status<>'reserved' THEN
    UPDATE axis_skill_execution_recovery AS rec
      SET status='settled',lease_owner=NULL,lease_expires_at=NULL,
          updated_at=now(),settled_at=coalesce(settled_at,now())
      WHERE rec.recovery_id=v_case.recovery_id;
    PERFORM axis_skill_recovery_append_event(v_case.recovery_id,
      'recovery.closed_without_dispatch',
      jsonb_build_object('reservation_status',v_res.status));
    RETURN QUERY SELECT v_case.recovery_id,'settled'::text,v_case.attempt_count;
    RETURN;
  END IF;
  IF v_case.status='leased' AND v_case.lease_expires_at>now() THEN
    RETURN QUERY SELECT v_case.recovery_id,'busy'::text,v_case.attempt_count;
    RETURN;
  END IF;
  IF v_case.attempt_count>=8 THEN
    UPDATE axis_skill_execution_recovery AS rec
      SET status='needs_review',lease_owner=NULL,lease_expires_at=NULL,
          last_error_code='recovery_attempt_limit',updated_at=now()
      WHERE rec.recovery_id=v_case.recovery_id;
    PERFORM axis_skill_recovery_append_event(v_case.recovery_id,
      'recovery.manual_review',
      jsonb_build_object('reason','recovery_attempt_limit',
                         'attempt_count',v_case.attempt_count));
    RETURN QUERY SELECT v_case.recovery_id,'needs_review'::text,v_case.attempt_count;
    RETURN;
  END IF;
  UPDATE axis_skill_execution_recovery AS rec
    SET status='leased',lease_owner=p_worker_id,
        lease_expires_at=now()+make_interval(secs=>p_lease_seconds),
        attempt_count=attempt_count+1,updated_at=now()
    WHERE rec.recovery_id=v_case.recovery_id
    RETURNING rec.* INTO v_case;
  PERFORM axis_skill_recovery_append_event(v_case.recovery_id,'recovery.claimed',
    jsonb_build_object('attempt',v_case.attempt_count,'worker_id',p_worker_id));
  RETURN QUERY SELECT v_case.recovery_id,'leased'::text,v_case.attempt_count;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_recovery_finalize(
  p_reservation_id uuid, p_worker_id uuid, p_runtime_status varchar,
  p_actual_cost_minor bigint, p_result_sha256 char(64), p_execution_id varchar,
  p_error_code varchar DEFAULT NULL
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER
SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_case axis_skill_execution_recovery%ROWTYPE;
  v_res axis_skill_quota_reservations%ROWTYPE;
  v_terminal varchar(16);
BEGIN
  SELECT * INTO v_case FROM axis_skill_execution_recovery
   WHERE tenant_id=v_tenant AND actor_id=v_actor
     AND reservation_id=p_reservation_id FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'recovery case not found'; END IF;
  IF v_case.status='settled' THEN RETURN 'settled'; END IF;
  IF v_case.status<>'leased' OR v_case.lease_owner<>p_worker_id
     OR v_case.lease_expires_at<=now() THEN
    RETURN 'lease_lost';
  END IF;
  IF p_runtime_status IS NULL OR p_runtime_status NOT IN ('succeeded','failed') THEN
    UPDATE axis_skill_execution_recovery AS rec
      SET status='needs_review',runtime_status='unknown',
          lease_owner=NULL,lease_expires_at=NULL,
          last_error_code=coalesce(p_error_code,'runtime_outcome_unverified'),
          updated_at=now()
      WHERE rec.recovery_id=v_case.recovery_id;
    PERFORM axis_skill_recovery_append_event(v_case.recovery_id,'recovery.manual_review',
      jsonb_build_object('reason',coalesce(p_error_code,'runtime_outcome_unverified')));
    RETURN 'needs_review';
  END IF;
  IF p_actual_cost_minor IS NULL OR p_actual_cost_minor<0
     OR p_result_sha256 IS NULL OR p_result_sha256 !~ '^[a-f0-9]{64}$'
     OR p_execution_id IS NULL OR length(p_execution_id)=0 OR length(p_execution_id)>256 THEN
    RAISE EXCEPTION 'verified runtime receipt fields are invalid';
  END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  IF NOT FOUND THEN RAISE EXCEPTION 'matching quota reservation not found'; END IF;
  IF p_actual_cost_minor>v_res.estimated_cost_minor THEN
    UPDATE axis_skill_execution_recovery AS rec
      SET status='needs_review',runtime_status=p_runtime_status,
          execution_id=p_execution_id,result_sha256=p_result_sha256,
          actual_cost_minor=p_actual_cost_minor,lease_owner=NULL,
          lease_expires_at=NULL,last_error_code='actual_cost_exceeds_reservation',
          updated_at=now()
      WHERE rec.recovery_id=v_case.recovery_id;
    PERFORM axis_skill_recovery_append_event(v_case.recovery_id,'recovery.manual_review',
      jsonb_build_object('reason','actual_cost_exceeds_reservation',
                         'actual_cost_minor',p_actual_cost_minor));
    RETURN 'needs_review';
  END IF;
  v_terminal := CASE WHEN p_runtime_status='succeeded' THEN 'settled' ELSE 'failed' END;
  PERFORM axis_skill_quota_settle(p_reservation_id,v_terminal,p_actual_cost_minor);
  UPDATE axis_skill_execution_recovery AS rec
    SET status='settled',runtime_status=p_runtime_status,
        execution_id=p_execution_id,result_sha256=p_result_sha256,
        actual_cost_minor=p_actual_cost_minor,lease_owner=NULL,
        lease_expires_at=NULL,last_error_code=NULL,updated_at=now(),settled_at=now()
    WHERE rec.recovery_id=v_case.recovery_id;
  PERFORM axis_skill_recovery_append_event(v_case.recovery_id,'recovery.settled',
    jsonb_build_object('runtime_status',p_runtime_status,
                       'actual_cost_minor',p_actual_cost_minor,
                       'execution_id',p_execution_id,
                       'result_sha256',p_result_sha256));
  RETURN 'settled';
END;
$$;

GRANT CREATE ON SCHEMA public TO axis_skills_owner;
ALTER FUNCTION axis_skill_recovery_append_event(uuid,varchar,jsonb) OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_recovery_register(uuid,varchar) OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_recovery_claim(uuid,uuid,integer) OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_recovery_finalize(uuid,uuid,varchar,bigint,character,varchar,varchar)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

GRANT SELECT, INSERT, UPDATE ON axis_skill_execution_recovery TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_skill_execution_recovery_events TO axis_skills_owner;
GRANT EXECUTE ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) TO axis_skills_owner;
REVOKE ALL ON axis_skill_execution_recovery,axis_skill_execution_recovery_events FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO axis_skills_recovery_worker;
GRANT SELECT ON axis_skill_execution_recovery,axis_skill_execution_recovery_events TO axis_skills_recovery_worker;
REVOKE ALL ON FUNCTION axis_skill_recovery_register(uuid,varchar) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_recovery_claim(uuid,uuid,integer) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_recovery_finalize(uuid,uuid,varchar,bigint,character,varchar,varchar) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_recovery_append_event(uuid,varchar,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION axis_skill_recovery_register(uuid,varchar) TO axis_skills_app;
GRANT EXECUTE ON FUNCTION axis_skill_recovery_claim(uuid,uuid,integer) TO axis_skills_recovery_worker;
GRANT EXECUTE ON FUNCTION axis_skill_recovery_finalize(uuid,uuid,varchar,bigint,character,varchar,varchar) TO axis_skills_recovery_worker;

COMMIT;
