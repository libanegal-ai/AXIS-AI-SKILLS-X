\set ON_ERROR_STOP on
CREATE EXTENSION IF NOT EXISTS pgcrypto;
\i services/identity/migrations/001_initial_identity_registry.sql
\i services/identity/migrations/002_rls_and_durable_audit.sql
\i services/identity/migrations/003_signed_tenant_context.sql
\i services/asset_registry/migrations/001_universal_assets.sql
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='axis_asset_app') THEN
  CREATE ROLE axis_asset_app NOLOGIN NOSUPERUSER NOBYPASSRLS;
 END IF;
END $$;
INSERT INTO axis_organisations(id,legal_name,display_name) VALUES
 ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','AXIS Tenant A','Tenant A'),
 ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','AXIS Tenant B','Tenant B');
INSERT INTO axis_tenants(id,organisation_id,tenant_key,name) VALUES
 ('11111111-1111-4111-8111-111111111111','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','tenant-a','Tenant A'),
 ('22222222-2222-4222-8222-222222222222','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','tenant-b','Tenant B');
INSERT INTO axis_accounts(id,email,display_name,password_hash) VALUES
 ('aaaaaaaa-0000-4000-8000-000000000001','a@example.invalid','Asset Actor A','argon2id-test-hash-not-for-authentication'),
 ('bbbbbbbb-0000-4000-8000-000000000002','b@example.invalid','Asset Actor B','argon2id-test-hash-not-for-authentication');
INSERT INTO axis_context_signing_keys(key_id,secret,active)
 VALUES('asset-ci-key',decode(repeat('6d',32),'hex'),TRUE);
GRANT USAGE ON SCHEMA public TO axis_asset_app;
GRANT SELECT,INSERT ON axis_universal_assets TO axis_asset_app;
GRANT EXECUTE ON FUNCTION axis_context_is_valid(),axis_current_tenant_id(),axis_current_actor_id() TO axis_asset_app;
DO $$ BEGIN
 IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_asset_app') THEN
  RAISE EXCEPTION 'asset app role must not bypass RLS';
 END IF;
END $$;
-- Tenant A signed transaction: create and read its asset.
BEGIN;
SET LOCAL ROLE axis_asset_app;
SELECT set_config('axis.tenant_id','11111111-1111-4111-8111-111111111111',true);
SELECT set_config('axis.actor_id','aaaaaaaa-0000-4000-8000-000000000001',true);
SELECT set_config('axis.context_id','asset-tenant-a',true);
SELECT set_config('axis.context_key_id','asset-ci-key',true);
SELECT set_config('axis.context_signature',encode(hmac(convert_to(
 '11111111-1111-4111-8111-111111111111|aaaaaaaa-0000-4000-8000-000000000001|asset-tenant-a|asset-ci-key','UTF8'),
 decode(repeat('6d',32),'hex'),'sha256'),'hex'),true);
INSERT INTO axis_universal_assets(tenant_id,asset_ref,mobility_domain,asset_type,identity_record,record_sha256,created_by)
VALUES('11111111-1111-4111-8111-111111111111','AX-AIR-001','aviation','aircraft',
 '{"manufacturer":"Example Aircraft","model":"Synthetic"}',repeat('a',64),
 'aaaaaaaa-0000-4000-8000-000000000001');
DO $$ BEGIN
 IF (SELECT count(*) FROM axis_universal_assets)<>1 THEN RAISE EXCEPTION 'tenant A cannot read own asset'; END IF;
END $$;
COMMIT;
-- Superuser-level integrity probe confirms the append-only trigger itself rejects mutation.
DO $$ BEGIN
 BEGIN
  UPDATE axis_universal_assets SET asset_type='forged'
   WHERE tenant_id='11111111-1111-4111-8111-111111111111' AND asset_ref='AX-AIR-001';
  RAISE EXCEPTION 'immutable asset update unexpectedly succeeded';
 EXCEPTION WHEN raise_exception THEN
  IF SQLERRM='immutable asset update unexpectedly succeeded' THEN RAISE; END IF;
 END;
END $$;
-- Tenant B sees no Tenant A records and cannot forge a Tenant A insert.
BEGIN;
SET LOCAL ROLE axis_asset_app;
SELECT set_config('axis.tenant_id','22222222-2222-4222-8222-222222222222',true);
SELECT set_config('axis.actor_id','bbbbbbbb-0000-4000-8000-000000000002',true);
SELECT set_config('axis.context_id','asset-tenant-b',true);
SELECT set_config('axis.context_key_id','asset-ci-key',true);
SELECT set_config('axis.context_signature',encode(hmac(convert_to(
 '22222222-2222-4222-8222-222222222222|bbbbbbbb-0000-4000-8000-000000000002|asset-tenant-b|asset-ci-key','UTF8'),
 decode(repeat('6d',32),'hex'),'sha256'),'hex'),true);
DO $$ BEGIN
 IF (SELECT count(*) FROM axis_universal_assets)<>0 THEN RAISE EXCEPTION 'tenant B read tenant A assets'; END IF;
 BEGIN
  INSERT INTO axis_universal_assets(tenant_id,asset_ref,mobility_domain,asset_type,identity_record,record_sha256,created_by)
  VALUES('11111111-1111-4111-8111-111111111111','AX-FORGE','aviation','aircraft','{}',repeat('b',64),
   'bbbbbbbb-0000-4000-8000-000000000002');
  RAISE EXCEPTION 'cross-tenant asset insert unexpectedly succeeded';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
END $$;
COMMIT;
\echo LIVE AXIS ASSET REGISTRY TENANT RLS VALIDATION PASSED
