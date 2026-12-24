\set ON_ERROR_STOP on
CREATE EXTENSION IF NOT EXISTS pgcrypto;
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='axis_identity_app') THEN
  CREATE ROLE axis_identity_app NOLOGIN NOSUPERUSER NOBYPASSRLS;
 END IF;
END $$;
\i services/identity/migrations/003_signed_tenant_context.sql
INSERT INTO axis_context_signing_keys(key_id,secret,active)
VALUES ('ci-key-v1',decode(repeat('ab',32),'hex'),TRUE)
ON CONFLICT (key_id) DO UPDATE SET secret=EXCLUDED.secret,active=TRUE;
GRANT EXECUTE ON FUNCTION axis_context_is_valid() TO axis_identity_app;
GRANT EXECUTE ON FUNCTION axis_current_tenant_id() TO axis_identity_app;
GRANT EXECUTE ON FUNCTION axis_current_actor_id() TO axis_identity_app;
SELECT encode(hmac(convert_to('123e4567-e89b-42d3-a456-426614174000|123e4567-e89b-42d3-a456-426614174001|ci-context-1|ci-key-v1','UTF8'),decode(repeat('ab',32),'hex'),'sha256'),'hex') AS sig \gset
SET ROLE axis_identity_app;
SELECT set_config('axis.tenant_id','123e4567-e89b-42d3-a456-426614174000',false);
SELECT set_config('axis.actor_id','123e4567-e89b-42d3-a456-426614174001',false);
SELECT set_config('axis.context_id','ci-context-1',false);
SELECT set_config('axis.context_key_id','ci-key-v1',false);
SELECT set_config('axis.context_signature',:'sig',false);
DO $$ BEGIN
 IF axis_current_tenant_id() IS DISTINCT FROM '123e4567-e89b-42d3-a456-426614174000'::uuid THEN
  RAISE EXCEPTION 'valid signed tenant context was rejected';
 END IF;
 IF axis_current_actor_id() IS DISTINCT FROM '123e4567-e89b-42d3-a456-426614174001'::uuid THEN
  RAISE EXCEPTION 'valid signed actor context was rejected';
 END IF;
 IF axis_context_is_valid() IS NOT TRUE THEN RAISE EXCEPTION 'signature should be valid'; END IF;
END $$;
SELECT set_config('axis.context_signature',repeat('0',64),false);
DO $$ BEGIN
 IF axis_current_tenant_id() IS NOT NULL THEN RAISE EXCEPTION 'tampered signature was accepted'; END IF;
END $$;
RESET ROLE;
SELECT set_config('axis.tenant_id','',false),set_config('axis.actor_id','',false),
       set_config('axis.context_id','',false),set_config('axis.context_key_id','',false),
       set_config('axis.context_signature','',false);
DO $$ BEGIN
 IF axis_current_tenant_id() IS NOT NULL THEN RAISE EXCEPTION 'missing context was accepted'; END IF;
END $$;
DO $$ BEGIN
 IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_identity_app') THEN
  RAISE EXCEPTION 'identity application role must not bypass RLS';
 END IF;
END $$;
\echo LIVE AXIS SIGNED TENANT CONTEXT VALIDATION PASSED
