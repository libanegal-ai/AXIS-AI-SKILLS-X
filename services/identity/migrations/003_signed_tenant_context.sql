-- AXIS signed transaction context for PostgreSQL RLS.
-- Apply after identity migrations 001 and 002. The HMAC key is provisioned separately
-- by a secret-management process; never commit production key material to source control.
BEGIN;

CREATE TABLE IF NOT EXISTS axis_context_signing_keys (
 key_id TEXT PRIMARY KEY CHECK (key_id ~ '^[a-zA-Z0-9._-]{1,64}$'),
 secret BYTEA NOT NULL CHECK (octet_length(secret) >= 32),
 active BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 rotated_at TIMESTAMPTZ
);
REVOKE ALL ON axis_context_signing_keys FROM PUBLIC;

CREATE OR REPLACE FUNCTION axis_context_is_valid()
RETURNS BOOLEAN
LANGUAGE plpgsql STABLE SECURITY DEFINER
SET search_path = public, pg_temp
AS $$
DECLARE
 v_tenant TEXT;
 v_actor TEXT;
 v_context TEXT;
 v_key_id TEXT;
 v_signature TEXT;
 v_secret BYTEA;
 v_material TEXT;
 v_expected TEXT;
BEGIN
 v_tenant := NULLIF(current_setting('axis.tenant_id', true), '');
 v_actor := NULLIF(current_setting('axis.actor_id', true), '');
 v_context := NULLIF(current_setting('axis.context_id', true), '');
 v_key_id := NULLIF(current_setting('axis.context_key_id', true), '');
 v_signature := NULLIF(current_setting('axis.context_signature', true), '');
 IF v_tenant IS NULL OR v_actor IS NULL OR v_context IS NULL
    OR v_key_id IS NULL OR v_signature IS NULL THEN
  RETURN FALSE;
 END IF;
 -- Validate UUID syntax before constructing a signed context.
 PERFORM v_tenant::uuid;
 PERFORM v_actor::uuid;
 SELECT secret INTO v_secret FROM axis_context_signing_keys
  WHERE key_id=v_key_id AND active=TRUE;
 IF NOT FOUND THEN RETURN FALSE; END IF;
 v_material := v_tenant || '|' || v_actor || '|' || v_context || '|' || v_key_id;
 v_expected := encode(hmac(convert_to(v_material,'UTF8'),v_secret,'sha256'),'hex');
 RETURN v_expected = lower(v_signature);
EXCEPTION WHEN OTHERS THEN
 RETURN FALSE;
END;
$$;

CREATE OR REPLACE FUNCTION axis_current_tenant_id()
RETURNS UUID LANGUAGE plpgsql STABLE SECURITY DEFINER
SET search_path = public, pg_temp
AS $$
BEGIN
 IF NOT axis_context_is_valid() THEN RETURN NULL; END IF;
 RETURN NULLIF(current_setting('axis.tenant_id',true),'')::uuid;
EXCEPTION WHEN OTHERS THEN RETURN NULL;
END;
$$;

CREATE OR REPLACE FUNCTION axis_current_actor_id()
RETURNS UUID LANGUAGE plpgsql STABLE SECURITY DEFINER
SET search_path = public, pg_temp
AS $$
BEGIN
 IF NOT axis_context_is_valid() THEN RETURN NULL; END IF;
 RETURN NULLIF(current_setting('axis.actor_id',true),'')::uuid;
EXCEPTION WHEN OTHERS THEN RETURN NULL;
END;
$$;

REVOKE ALL ON FUNCTION axis_context_is_valid() FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_current_tenant_id() FROM PUBLIC;
REVOKE ALL ON FUNCTION axis_current_actor_id() FROM PUBLIC;
-- Runtime access is granted explicitly to the service role during deployment.
COMMIT;

-- Deployment:
-- 1. Provision a >=256-bit random key from KMS/secret manager into
--    axis_context_signing_keys using a privileged migration/secret-rotation role.
-- 2. Give the trusted API/worker only the matching key through workload identity.
-- 3. The application must sign tenant_id|actor_id|context_id|key_id for every transaction.
-- 4. Do not grant the application SELECT on axis_context_signing_keys.
-- 5. Grant EXECUTE on the three context functions to the application runtime role.
-- 6. Rotate keys by inserting a new active key, rolling services, then deactivating old keys.
