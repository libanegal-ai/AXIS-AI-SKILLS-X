-- AXIS GCTI decision, atomic quota ledger and append-only execution evidence.
-- Apply after 004_skill_registry.sql. Requires axis_current_tenant_id/actor_id.
BEGIN;

CREATE TABLE IF NOT EXISTS axis_skill_quota_budgets (
  tenant_id uuid NOT NULL,
  actor_id uuid NOT NULL,
  currency char(3) NOT NULL CHECK (currency ~ '^[A-Z]{3}$'),
  quota_limit_minor bigint NOT NULL CHECK (quota_limit_minor >= 0),
  reserved_minor bigint NOT NULL DEFAULT 0 CHECK (reserved_minor >= 0),
  spent_minor bigint NOT NULL DEFAULT 0 CHECK (spent_minor >= 0),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, actor_id, currency),
  CHECK (reserved_minor + spent_minor <= quota_limit_minor)
);

CREATE TABLE IF NOT EXISTS axis_gcti_policy_decisions (
  decision_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  actor_id uuid NOT NULL,
  skill_id varchar(128) NOT NULL,
  skill_version varchar(100) NOT NULL,
  input_sha256 char(64) NOT NULL CHECK (input_sha256 ~ '^[a-f0-9]{64}$'),
  policy_version varchar(64) NOT NULL,
  decision varchar(8) NOT NULL CHECK (decision IN ('allow','deny')),
  reason_codes jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(reason_codes)='array'),
  approval_reference varchar(256),
  decided_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS axis_skill_quota_reservations (
  reservation_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  actor_id uuid NOT NULL,
  skill_id varchar(128) NOT NULL,
  skill_version varchar(100) NOT NULL,
  idempotency_key varchar(128) NOT NULL,
  input_sha256 char(64) NOT NULL CHECK (input_sha256 ~ '^[a-f0-9]{64}$'),
  estimated_cost_minor bigint NOT NULL CHECK (estimated_cost_minor >= 0),
  actual_cost_minor bigint,
  currency char(3) NOT NULL CHECK (currency ~ '^[A-Z]{3}$'),
  policy_decision_id uuid REFERENCES axis_gcti_policy_decisions(decision_id),
  status varchar(16) NOT NULL DEFAULT 'reserved'
    CHECK (status IN ('reserved','settled','cancelled','failed')),
  created_at timestamptz NOT NULL DEFAULT now(),
  settled_at timestamptz,
  UNIQUE (tenant_id, actor_id, idempotency_key),
  CHECK (actual_cost_minor IS NULL OR actual_cost_minor >= 0)
);

CREATE TABLE IF NOT EXISTS axis_skill_execution_evidence (
  evidence_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  actor_id uuid NOT NULL,
  reservation_id uuid REFERENCES axis_skill_quota_reservations(reservation_id),
  execution_id varchar(256),
  event_type varchar(96) NOT NULL,
  payload_json jsonb NOT NULL,
  payload_sha256 char(64) NOT NULL CHECK (payload_sha256 ~ '^[a-f0-9]{64} timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS axis_gcti_decisions_tenant_time_idx
  ON axis_gcti_policy_decisions(tenant_id, decided_at DESC);
CREATE INDEX IF NOT EXISTS axis_skill_reservations_tenant_status_idx
  ON axis_skill_quota_reservations(tenant_id, status, created_at DESC);
CREATE INDEX IF NOT EXISTS axis_skill_evidence_tenant_time_idx
  ON axis_skill_execution_evidence(tenant_id, occurred_at DESC);

DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'axis_skill_quota_budgets',
    'axis_gcti_policy_decisions',
    'axis_skill_quota_reservations',
    'axis_skill_execution_evidence'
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

CREATE OR REPLACE FUNCTION axis_skill_immutable_evidence()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'AXIS GCTI decisions and execution evidence are append-only';
END;
$$;
DROP TRIGGER IF EXISTS axis_gcti_decisions_no_mutation ON axis_gcti_policy_decisions;
CREATE TRIGGER axis_gcti_decisions_no_mutation
  BEFORE UPDATE OR DELETE ON axis_gcti_policy_decisions
  FOR EACH ROW EXECUTE FUNCTION axis_skill_immutable_evidence();
DROP TRIGGER IF EXISTS axis_skill_evidence_no_mutation ON axis_skill_execution_evidence;
CREATE TRIGGER axis_skill_evidence_no_mutation
  BEFORE UPDATE OR DELETE ON axis_skill_execution_evidence
  FOR EACH ROW EXECUTE FUNCTION axis_skill_immutable_evidence();

CREATE OR REPLACE FUNCTION axis_skill_quota_reserve(
  p_skill_id varchar, p_skill_version varchar, p_idempotency_key varchar,
  p_input_sha256 char(64), p_estimated_cost_minor bigint, p_currency char(3),
  p_policy_decision_id uuid DEFAULT NULL
) RETURNS TABLE(reservation_id uuid, reservation_status text)
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_budget axis_skill_quota_budgets%ROWTYPE;
  v_existing axis_skill_quota_reservations%ROWTYPE;
  v_id uuid;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_skill_id IS NULL OR p_skill_version IS NULL OR p_idempotency_key IS NULL
     OR length(p_idempotency_key) < 8
     OR p_estimated_cost_minor IS NULL OR p_estimated_cost_minor < 0
     OR p_input_sha256 IS NULL OR p_input_sha256 !~ '^[a-f0-9]{64}$'
     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM axis_gcti_policy_decisions d
      WHERE d.decision_id=p_policy_decision_id AND d.tenant_id=v_tenant
        AND d.actor_id=v_actor AND d.skill_id=p_skill_id
        AND d.skill_version=p_skill_version AND d.input_sha256=p_input_sha256
        AND d.decision='allow') THEN
    RAISE EXCEPTION 'matching GCTI allow decision is required';
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status IS NULL OR p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor IS NULL OR p_actual_cost_minor < 0 OR p_reservation_id IS NULL THEN
    RAISE EXCEPTION 'invalid settlement input';
  END IF;
  -- Lock budget before reservation in the same order as reserve(), preventing
  -- a budget/reservation lock inversion under concurrent settlement and retry.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  PERFORM 1 FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency
   FOR UPDATE;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

-- Functions execute as a dedicated non-owner, non-BYPASSRLS role.
-- Provision this role before applying the migration; do not use postgres/superuser.
GRANT USAGE, CREATE ON SCHEMA public TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_skills_owner;
GRANT SELECT, INSERT, UPDATE ON axis_skill_quota_reservations TO axis_skills_owner;
GRANT SELECT, UPDATE ON axis_skill_quota_budgets TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid)
  OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_settle(uuid,varchar,bigint)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 OR p_policy_decision_id IS NULL THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3} 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM axis_gcti_policy_decisions d
      WHERE d.decision_id=p_policy_decision_id AND d.tenant_id=v_tenant
        AND d.actor_id=v_actor AND d.skill_id=p_skill_id
        AND d.skill_version=p_skill_version AND d.input_sha256=p_input_sha256
        AND d.decision='allow') THEN
    RAISE EXCEPTION 'matching GCTI allow decision is required';
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status IS NULL OR p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor IS NULL OR p_actual_cost_minor < 0 OR p_reservation_id IS NULL THEN
    RAISE EXCEPTION 'invalid settlement input';
  END IF;
  -- Lock budget before reservation in the same order as reserve(), preventing
  -- a budget/reservation lock inversion under concurrent settlement and retry.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  PERFORM 1 FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency
   FOR UPDATE;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

-- Functions execute as a dedicated non-owner, non-BYPASSRLS role.
-- Provision this role before applying the migration; do not use postgres/superuser.
GRANT USAGE, CREATE ON SCHEMA public TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_skills_owner;
GRANT SELECT, INSERT, UPDATE ON axis_skill_quota_reservations TO axis_skills_owner;
GRANT SELECT, UPDATE ON axis_skill_quota_budgets TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid)
  OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_settle(uuid,varchar,bigint)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 OR p_policy_decision_id IS NULL THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM axis_gcti_policy_decisions d
      WHERE d.decision_id=p_policy_decision_id AND d.tenant_id=v_tenant
        AND d.actor_id=v_actor AND d.skill_id=p_skill_id
        AND d.skill_version=p_skill_version AND d.input_sha256=p_input_sha256
        AND d.decision='allow') THEN
    RAISE EXCEPTION 'matching GCTI allow decision is required';
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status IS NULL OR p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor IS NULL OR p_actual_cost_minor < 0 OR p_reservation_id IS NULL THEN
    RAISE EXCEPTION 'invalid settlement input';
  END IF;
  -- Lock budget before reservation in the same order as reserve(), preventing
  -- a budget/reservation lock inversion under concurrent settlement and retry.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  PERFORM 1 FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency
   FOR UPDATE;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

-- Functions execute as a dedicated non-owner, non-BYPASSRLS role.
-- Provision this role before applying the migration; do not use postgres/superuser.
GRANT USAGE, CREATE ON SCHEMA public TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_skills_owner;
GRANT SELECT, INSERT, UPDATE ON axis_skill_quota_reservations TO axis_skills_owner;
GRANT SELECT, UPDATE ON axis_skill_quota_budgets TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid)
  OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_settle(uuid,varchar,bigint)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 OR p_policy_decision_id IS NULL THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
),
  event_key char(64) NOT NULL CHECK (event_key ~ '^[a-f0-9]{64} timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS axis_gcti_decisions_tenant_time_idx
  ON axis_gcti_policy_decisions(tenant_id, decided_at DESC);
CREATE INDEX IF NOT EXISTS axis_skill_reservations_tenant_status_idx
  ON axis_skill_quota_reservations(tenant_id, status, created_at DESC);
CREATE INDEX IF NOT EXISTS axis_skill_evidence_tenant_time_idx
  ON axis_skill_execution_evidence(tenant_id, occurred_at DESC);

DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'axis_skill_quota_budgets',
    'axis_gcti_policy_decisions',
    'axis_skill_quota_reservations',
    'axis_skill_execution_evidence'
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

CREATE OR REPLACE FUNCTION axis_skill_immutable_evidence()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'AXIS GCTI decisions and execution evidence are append-only';
END;
$$;
DROP TRIGGER IF EXISTS axis_gcti_decisions_no_mutation ON axis_gcti_policy_decisions;
CREATE TRIGGER axis_gcti_decisions_no_mutation
  BEFORE UPDATE OR DELETE ON axis_gcti_policy_decisions
  FOR EACH ROW EXECUTE FUNCTION axis_skill_immutable_evidence();
DROP TRIGGER IF EXISTS axis_skill_evidence_no_mutation ON axis_skill_execution_evidence;
CREATE TRIGGER axis_skill_evidence_no_mutation
  BEFORE UPDATE OR DELETE ON axis_skill_execution_evidence
  FOR EACH ROW EXECUTE FUNCTION axis_skill_immutable_evidence();

CREATE OR REPLACE FUNCTION axis_skill_quota_reserve(
  p_skill_id varchar, p_skill_version varchar, p_idempotency_key varchar,
  p_input_sha256 char(64), p_estimated_cost_minor bigint, p_currency char(3),
  p_policy_decision_id uuid DEFAULT NULL
) RETURNS TABLE(reservation_id uuid, reservation_status text)
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_budget axis_skill_quota_budgets%ROWTYPE;
  v_existing axis_skill_quota_reservations%ROWTYPE;
  v_id uuid;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_skill_id IS NULL OR p_skill_version IS NULL OR p_idempotency_key IS NULL
     OR length(p_idempotency_key) < 8
     OR p_estimated_cost_minor IS NULL OR p_estimated_cost_minor < 0
     OR p_input_sha256 IS NULL OR p_input_sha256 !~ '^[a-f0-9]{64}$'
     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM axis_gcti_policy_decisions d
      WHERE d.decision_id=p_policy_decision_id AND d.tenant_id=v_tenant
        AND d.actor_id=v_actor AND d.skill_id=p_skill_id
        AND d.skill_version=p_skill_version AND d.input_sha256=p_input_sha256
        AND d.decision='allow') THEN
    RAISE EXCEPTION 'matching GCTI allow decision is required';
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status IS NULL OR p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor IS NULL OR p_actual_cost_minor < 0 OR p_reservation_id IS NULL THEN
    RAISE EXCEPTION 'invalid settlement input';
  END IF;
  -- Lock budget before reservation in the same order as reserve(), preventing
  -- a budget/reservation lock inversion under concurrent settlement and retry.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  PERFORM 1 FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency
   FOR UPDATE;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

-- Functions execute as a dedicated non-owner, non-BYPASSRLS role.
-- Provision this role before applying the migration; do not use postgres/superuser.
GRANT USAGE, CREATE ON SCHEMA public TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_skills_owner;
GRANT SELECT, INSERT, UPDATE ON axis_skill_quota_reservations TO axis_skills_owner;
GRANT SELECT, UPDATE ON axis_skill_quota_budgets TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid)
  OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_settle(uuid,varchar,bigint)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 OR p_policy_decision_id IS NULL THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3} 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM axis_gcti_policy_decisions d
      WHERE d.decision_id=p_policy_decision_id AND d.tenant_id=v_tenant
        AND d.actor_id=v_actor AND d.skill_id=p_skill_id
        AND d.skill_version=p_skill_version AND d.input_sha256=p_input_sha256
        AND d.decision='allow') THEN
    RAISE EXCEPTION 'matching GCTI allow decision is required';
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status IS NULL OR p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor IS NULL OR p_actual_cost_minor < 0 OR p_reservation_id IS NULL THEN
    RAISE EXCEPTION 'invalid settlement input';
  END IF;
  -- Lock budget before reservation in the same order as reserve(), preventing
  -- a budget/reservation lock inversion under concurrent settlement and retry.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  PERFORM 1 FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency
   FOR UPDATE;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

-- Functions execute as a dedicated non-owner, non-BYPASSRLS role.
-- Provision this role before applying the migration; do not use postgres/superuser.
GRANT USAGE, CREATE ON SCHEMA public TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_skills_owner;
GRANT SELECT, INSERT, UPDATE ON axis_skill_quota_reservations TO axis_skills_owner;
GRANT SELECT, UPDATE ON axis_skill_quota_budgets TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid)
  OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_settle(uuid,varchar,bigint)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 OR p_policy_decision_id IS NULL THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM axis_gcti_policy_decisions d
      WHERE d.decision_id=p_policy_decision_id AND d.tenant_id=v_tenant
        AND d.actor_id=v_actor AND d.skill_id=p_skill_id
        AND d.skill_version=p_skill_version AND d.input_sha256=p_input_sha256
        AND d.decision='allow') THEN
    RAISE EXCEPTION 'matching GCTI allow decision is required';
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status IS NULL OR p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor IS NULL OR p_actual_cost_minor < 0 OR p_reservation_id IS NULL THEN
    RAISE EXCEPTION 'invalid settlement input';
  END IF;
  -- Lock budget before reservation in the same order as reserve(), preventing
  -- a budget/reservation lock inversion under concurrent settlement and retry.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  PERFORM 1 FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency
   FOR UPDATE;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

-- Functions execute as a dedicated non-owner, non-BYPASSRLS role.
-- Provision this role before applying the migration; do not use postgres/superuser.
GRANT USAGE, CREATE ON SCHEMA public TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_skills_owner;
GRANT SELECT, INSERT, UPDATE ON axis_skill_quota_reservations TO axis_skills_owner;
GRANT SELECT, UPDATE ON axis_skill_quota_budgets TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid)
  OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_settle(uuid,varchar,bigint)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 OR p_policy_decision_id IS NULL THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
),
  occurred_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, actor_id, event_key)
);

CREATE INDEX IF NOT EXISTS axis_gcti_decisions_tenant_time_idx
  ON axis_gcti_policy_decisions(tenant_id, decided_at DESC);
CREATE INDEX IF NOT EXISTS axis_skill_reservations_tenant_status_idx
  ON axis_skill_quota_reservations(tenant_id, status, created_at DESC);
CREATE INDEX IF NOT EXISTS axis_skill_evidence_tenant_time_idx
  ON axis_skill_execution_evidence(tenant_id, occurred_at DESC);

DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'axis_skill_quota_budgets',
    'axis_gcti_policy_decisions',
    'axis_skill_quota_reservations',
    'axis_skill_execution_evidence'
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

CREATE OR REPLACE FUNCTION axis_skill_immutable_evidence()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'AXIS GCTI decisions and execution evidence are append-only';
END;
$$;
DROP TRIGGER IF EXISTS axis_gcti_decisions_no_mutation ON axis_gcti_policy_decisions;
CREATE TRIGGER axis_gcti_decisions_no_mutation
  BEFORE UPDATE OR DELETE ON axis_gcti_policy_decisions
  FOR EACH ROW EXECUTE FUNCTION axis_skill_immutable_evidence();
DROP TRIGGER IF EXISTS axis_skill_evidence_no_mutation ON axis_skill_execution_evidence;
CREATE TRIGGER axis_skill_evidence_no_mutation
  BEFORE UPDATE OR DELETE ON axis_skill_execution_evidence
  FOR EACH ROW EXECUTE FUNCTION axis_skill_immutable_evidence();

CREATE OR REPLACE FUNCTION axis_skill_quota_reserve(
  p_skill_id varchar, p_skill_version varchar, p_idempotency_key varchar,
  p_input_sha256 char(64), p_estimated_cost_minor bigint, p_currency char(3),
  p_policy_decision_id uuid DEFAULT NULL
) RETURNS TABLE(reservation_id uuid, reservation_status text)
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_budget axis_skill_quota_budgets%ROWTYPE;
  v_existing axis_skill_quota_reservations%ROWTYPE;
  v_id uuid;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_skill_id IS NULL OR p_skill_version IS NULL OR p_idempotency_key IS NULL
     OR length(p_idempotency_key) < 8
     OR p_estimated_cost_minor IS NULL OR p_estimated_cost_minor < 0
     OR p_input_sha256 IS NULL OR p_input_sha256 !~ '^[a-f0-9]{64}$'
     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM axis_gcti_policy_decisions d
      WHERE d.decision_id=p_policy_decision_id AND d.tenant_id=v_tenant
        AND d.actor_id=v_actor AND d.skill_id=p_skill_id
        AND d.skill_version=p_skill_version AND d.input_sha256=p_input_sha256
        AND d.decision='allow') THEN
    RAISE EXCEPTION 'matching GCTI allow decision is required';
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status IS NULL OR p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor IS NULL OR p_actual_cost_minor < 0 OR p_reservation_id IS NULL THEN
    RAISE EXCEPTION 'invalid settlement input';
  END IF;
  -- Lock budget before reservation in the same order as reserve(), preventing
  -- a budget/reservation lock inversion under concurrent settlement and retry.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  PERFORM 1 FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency
   FOR UPDATE;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

-- Functions execute as a dedicated non-owner, non-BYPASSRLS role.
-- Provision this role before applying the migration; do not use postgres/superuser.
GRANT USAGE, CREATE ON SCHEMA public TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_skills_owner;
GRANT SELECT, INSERT, UPDATE ON axis_skill_quota_reservations TO axis_skills_owner;
GRANT SELECT, UPDATE ON axis_skill_quota_budgets TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid)
  OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_settle(uuid,varchar,bigint)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 OR p_policy_decision_id IS NULL THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3} 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM axis_gcti_policy_decisions d
      WHERE d.decision_id=p_policy_decision_id AND d.tenant_id=v_tenant
        AND d.actor_id=v_actor AND d.skill_id=p_skill_id
        AND d.skill_version=p_skill_version AND d.input_sha256=p_input_sha256
        AND d.decision='allow') THEN
    RAISE EXCEPTION 'matching GCTI allow decision is required';
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status IS NULL OR p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor IS NULL OR p_actual_cost_minor < 0 OR p_reservation_id IS NULL THEN
    RAISE EXCEPTION 'invalid settlement input';
  END IF;
  -- Lock budget before reservation in the same order as reserve(), preventing
  -- a budget/reservation lock inversion under concurrent settlement and retry.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  PERFORM 1 FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency
   FOR UPDATE;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

-- Functions execute as a dedicated non-owner, non-BYPASSRLS role.
-- Provision this role before applying the migration; do not use postgres/superuser.
GRANT USAGE, CREATE ON SCHEMA public TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_skills_owner;
GRANT SELECT, INSERT, UPDATE ON axis_skill_quota_reservations TO axis_skills_owner;
GRANT SELECT, UPDATE ON axis_skill_quota_budgets TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid)
  OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_settle(uuid,varchar,bigint)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 OR p_policy_decision_id IS NULL THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF NOT EXISTS (SELECT 1 FROM axis_gcti_policy_decisions d
      WHERE d.decision_id=p_policy_decision_id AND d.tenant_id=v_tenant
        AND d.actor_id=v_actor AND d.skill_id=p_skill_id
        AND d.skill_version=p_skill_version AND d.input_sha256=p_input_sha256
        AND d.decision='allow') THEN
    RAISE EXCEPTION 'matching GCTI allow decision is required';
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status IS NULL OR p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor IS NULL OR p_actual_cost_minor < 0 OR p_reservation_id IS NULL THEN
    RAISE EXCEPTION 'invalid settlement input';
  END IF;
  -- Lock budget before reservation in the same order as reserve(), preventing
  -- a budget/reservation lock inversion under concurrent settlement and retry.
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  PERFORM 1 FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency
   FOR UPDATE;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

-- Functions execute as a dedicated non-owner, non-BYPASSRLS role.
-- Provision this role before applying the migration; do not use postgres/superuser.
GRANT USAGE, CREATE ON SCHEMA public TO axis_skills_owner;
GRANT SELECT, INSERT ON axis_gcti_policy_decisions TO axis_skills_owner;
GRANT SELECT, INSERT, UPDATE ON axis_skill_quota_reservations TO axis_skills_owner;
GRANT SELECT, UPDATE ON axis_skill_quota_budgets TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,character,bigint,character,uuid)
  OWNER TO axis_skills_owner;
ALTER FUNCTION axis_skill_quota_settle(uuid,varchar,bigint)
  OWNER TO axis_skills_owner;
REVOKE CREATE ON SCHEMA public FROM axis_skills_owner;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;

     OR p_currency IS NULL OR p_currency !~ '^[A-Z]{3}$' THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
 OR p_policy_decision_id IS NULL THEN
    RAISE EXCEPTION 'invalid quota reservation input';
  END IF;

  SELECT * INTO v_budget FROM axis_skill_quota_budgets
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency
   FOR UPDATE;
  IF NOT FOUND THEN RETURN QUERY SELECT NULL::uuid, 'quota_unconfigured'::text; RETURN; END IF;

  SELECT * INTO v_existing FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND idempotency_key=p_idempotency_key;
  IF FOUND THEN
    IF v_existing.skill_id=p_skill_id AND v_existing.skill_version=p_skill_version
       AND v_existing.input_sha256=p_input_sha256
       AND v_existing.estimated_cost_minor=p_estimated_cost_minor
       AND v_existing.currency=p_currency THEN
      RETURN QUERY SELECT v_existing.reservation_id, ('replay:' || v_existing.status)::text;
    ELSE
      RETURN QUERY SELECT NULL::uuid, 'idempotency_conflict'::text;
    END IF;
    RETURN;
  END IF;

  IF v_budget.reserved_minor + v_budget.spent_minor + p_estimated_cost_minor > v_budget.quota_limit_minor THEN
    RETURN QUERY SELECT NULL::uuid, 'quota_exceeded'::text; RETURN;
  END IF;

  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor+p_estimated_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=p_currency;
  INSERT INTO axis_skill_quota_reservations
    (tenant_id,actor_id,skill_id,skill_version,idempotency_key,input_sha256,
     estimated_cost_minor,currency,policy_decision_id)
  VALUES
    (v_tenant,v_actor,p_skill_id,p_skill_version,p_idempotency_key,p_input_sha256,
     p_estimated_cost_minor,p_currency,p_policy_decision_id)
  RETURNING axis_skill_quota_reservations.reservation_id INTO v_id;
  RETURN QUERY SELECT v_id, 'reserved'::text;
END;
$$;

CREATE OR REPLACE FUNCTION axis_skill_quota_settle(
  p_reservation_id uuid, p_terminal_status varchar,
  p_actual_cost_minor bigint
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE
  v_tenant uuid := axis_current_tenant_id();
  v_actor uuid := axis_current_actor_id();
  v_res axis_skill_quota_reservations%ROWTYPE;
BEGIN
  IF v_tenant IS NULL OR v_actor IS NULL THEN RAISE EXCEPTION 'trusted tenant and actor context required'; END IF;
  IF p_terminal_status NOT IN ('settled','cancelled','failed')
     OR p_actual_cost_minor < 0 THEN RAISE EXCEPTION 'invalid settlement input'; END IF;
  SELECT * INTO v_res FROM axis_skill_quota_reservations
   WHERE tenant_id=v_tenant AND actor_id=v_actor AND reservation_id=p_reservation_id
   FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'quota reservation not found'; END IF;
  IF v_res.status <> 'reserved' THEN
    IF v_res.status=p_terminal_status AND v_res.actual_cost_minor=p_actual_cost_minor THEN
      RETURN 'idempotent_replay';
    END IF;
    RAISE EXCEPTION 'reservation already settled with different outcome';
  END IF;
  IF p_terminal_status='cancelled' AND p_actual_cost_minor<>0 THEN
    RAISE EXCEPTION 'cancelled reservation must have zero actual cost';
  END IF;
  IF p_actual_cost_minor > v_res.estimated_cost_minor THEN
    RAISE EXCEPTION 'actual cost exceeds reserved estimate; reconciliation required';
  END IF;
  UPDATE axis_skill_quota_budgets
    SET reserved_minor=reserved_minor-v_res.estimated_cost_minor,
        spent_minor=spent_minor+p_actual_cost_minor, updated_at=now()
    WHERE tenant_id=v_tenant AND actor_id=v_actor AND currency=v_res.currency;
  UPDATE axis_skill_quota_reservations
    SET status=p_terminal_status, actual_cost_minor=p_actual_cost_minor, settled_at=now()
    WHERE reservation_id=p_reservation_id AND tenant_id=v_tenant AND actor_id=v_actor;
  RETURN 'settled';
END;
$$;

REVOKE ALL ON axis_skill_quota_budgets, axis_gcti_policy_decisions,
  axis_skill_quota_reservations, axis_skill_execution_evidence FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_reserve(varchar,varchar,varchar,char(64),bigint,char(3),uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_skill_quota_settle(uuid,varchar,bigint) FROM PUBLIC;
-- Grant exact table/function privileges to a dedicated non-owner runtime role
-- after role design, KMS context provisioning and security review.

COMMIT;
