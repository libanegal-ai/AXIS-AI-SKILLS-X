\set ON_ERROR_STOP on
CREATE EXTENSION IF NOT EXISTS pgcrypto;
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='axis_infra_signed_app') THEN
  CREATE ROLE axis_infra_signed_app NOLOGIN NOSUPERUSER NOBYPASSRLS;
 END IF;
END $$;

\i services/identity/migrations/003_signed_tenant_context.sql
\i services/battery_energy_integration/migrations/001_battery_energy_shared_evidence.sql
\i services/battery_energy_repository/migrations/002_battery_energy_production.sql
\i services/battery_energy_repository/migrations/003_signed_tenant_rls.sql
INSERT INTO axis_context_signing_keys(key_id,secret,active)
VALUES ('axis-live-ci-v1',decode(repeat('5c',32),'hex'),TRUE)
ON CONFLICT (key_id) DO UPDATE SET secret=EXCLUDED.secret,active=TRUE;
GRANT EXECUTE ON FUNCTION axis_context_is_valid() TO axis_infra_signed_app;
GRANT EXECUTE ON FUNCTION axis_current_tenant_id() TO axis_infra_signed_app;
GRANT EXECUTE ON FUNCTION axis_current_actor_id() TO axis_infra_signed_app;
GRANT SELECT,INSERT,UPDATE ON axis_battery_assets TO axis_infra_signed_app;
GRANT SELECT,INSERT ON axis_battery_evidence TO axis_infra_signed_app;
GRANT SELECT,INSERT ON axis_battery_skill_runs TO axis_infra_signed_app;
GRANT SELECT,INSERT ON axis_battery_audit_events TO axis_infra_signed_app;
GRANT SELECT,INSERT ON axis_battery_regulatory_obligations TO axis_infra_signed_app;

\i services/infrastructure-persistence/migrations/001_infrastructure_snapshots_and_events.sql
GRANT USAGE ON SCHEMA public TO axis_infra_signed_app;
GRANT SELECT,INSERT ON axis_infrastructure_graph_snapshots TO axis_infra_signed_app;
GRANT SELECT,INSERT ON axis_infrastructure_source_events TO axis_infra_signed_app;

-- Tenant A: a real HMAC-signed context, transaction-local settings, and own writes.
BEGIN;
SET LOCAL ROLE axis_infra_signed_app;
SELECT set_config('axis.tenant_id','11111111-1111-4111-8111-111111111111',true);
SELECT set_config('axis.actor_id','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',true);
SELECT set_config('axis.context_id','signed-tenant-a-1',true);
SELECT set_config('axis.context_key_id','axis-live-ci-v1',true);
SELECT set_config('axis.context_signature',encode(hmac(convert_to(
 '11111111-1111-4111-8111-111111111111|aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa|signed-tenant-a-1|axis-live-ci-v1','UTF8'),
 decode(repeat('5c',32),'hex'),'sha256'),'hex'),true);
DO $$ BEGIN
 IF axis_current_tenant_id() IS DISTINCT FROM '11111111-1111-4111-8111-111111111111'::uuid THEN
  RAISE EXCEPTION 'tenant A signed context rejected';
 END IF;
 IF axis_current_actor_id() IS DISTINCT FROM 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'::uuid THEN
  RAISE EXCEPTION 'tenant A actor context rejected';
 END IF;
 IF axis_context_is_valid() IS NOT TRUE THEN RAISE EXCEPTION 'tenant A HMAC invalid'; END IF;
END $$;
INSERT INTO axis_infrastructure_graph_snapshots(tenant_id,graph_sha256,graph_json,source_record_count)
VALUES ('11111111-1111-4111-8111-111111111111',repeat('a',64),
 '{"tenant_ref":"11111111-1111-4111-8111-111111111111","nodes":["asset-a"],"edges":[]}'::jsonb,1);
INSERT INTO axis_infrastructure_source_events
(tenant_id,source_ref,event_id,idempotency_key,event_type,asset_ref,observed_at,event_json,payload_sha256)
VALUES ('11111111-1111-4111-8111-111111111111','src-a','evt-a','idem-a','telemetry.snapshot','asset-a',
 '2026-12-24T10:00:00Z','{"payload":{"temperature":22.5}}'::jsonb,repeat('b',64));
DO $$ BEGIN
 IF (SELECT count(*) FROM axis_infrastructure_graph_snapshots)<>1 THEN RAISE EXCEPTION 'tenant A graph missing'; END IF;
 IF (SELECT count(*) FROM axis_infrastructure_source_events)<>1 THEN RAISE EXCEPTION 'tenant A event missing'; END IF;
END $$;
COMMIT;

-- Tenant B has a separately signed context and must not read tenant A rows.
BEGIN;
SET LOCAL ROLE axis_infra_signed_app;
SELECT set_config('axis.tenant_id','22222222-2222-4222-8222-222222222222',true);
SELECT set_config('axis.actor_id','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb',true);
SELECT set_config('axis.context_id','signed-tenant-b-1',true);
SELECT set_config('axis.context_key_id','axis-live-ci-v1',true);
SELECT set_config('axis.context_signature',encode(hmac(convert_to(
 '22222222-2222-4222-8222-222222222222|bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb|signed-tenant-b-1|axis-live-ci-v1','UTF8'),
 decode(repeat('5c',32),'hex'),'sha256'),'hex'),true);
DO $$ BEGIN
 IF axis_context_is_valid() IS NOT TRUE THEN RAISE EXCEPTION 'tenant B HMAC invalid'; END IF;
 IF axis_current_tenant_id() IS DISTINCT FROM '22222222-2222-4222-8222-222222222222'::uuid THEN
  RAISE EXCEPTION 'tenant B context rejected';
 END IF;
 IF (SELECT count(*) FROM axis_infrastructure_graph_snapshots)<>0 THEN
  RAISE EXCEPTION 'tenant B read tenant A graph';
 END IF;
 IF (SELECT count(*) FROM axis_infrastructure_source_events)<>0 THEN
  RAISE EXCEPTION 'tenant B read tenant A event';
 END IF;
END $$;

-- Cross-tenant writes must fail closed under the signed tenant B context.
DO $$ BEGIN
 BEGIN
  INSERT INTO axis_infrastructure_graph_snapshots(tenant_id,graph_sha256,graph_json,source_record_count)
  VALUES ('11111111-1111-4111-8111-111111111111',repeat('c',64),
   '{"tenant_ref":"11111111-1111-4111-8111-111111111111","nodes":["forged"],"edges":[]}'::jsonb,1);
  RAISE EXCEPTION 'cross-tenant graph insert unexpectedly succeeded';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
 BEGIN
  INSERT INTO axis_infrastructure_source_events
   (tenant_id,source_ref,event_id,idempotency_key,event_type,asset_ref,observed_at,event_json,payload_sha256)
  VALUES ('11111111-1111-4111-8111-111111111111','src-b','evt-b','idem-b','telemetry.snapshot','asset-b',
   '2026-12-24T10:00:00Z','{"payload":{}}'::jsonb,repeat('d',64));
  RAISE EXCEPTION 'cross-tenant event insert unexpectedly succeeded';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
END $$;
INSERT INTO axis_infrastructure_graph_snapshots(tenant_id,graph_sha256,graph_json,source_record_count)
VALUES ('22222222-2222-4222-8222-222222222222',repeat('e',64),
 '{"tenant_ref":"22222222-2222-4222-8222-222222222222","nodes":["asset-b"],"edges":[]}'::jsonb,1);
DO $$ BEGIN
 IF (SELECT count(*) FROM axis_infrastructure_graph_snapshots)<>1 THEN
  RAISE EXCEPTION 'tenant B own graph write failed';
 END IF;
END $$;
COMMIT;

-- Invalid/tampered HMAC cannot resolve a tenant, so RLS exposes no rows.
BEGIN;
SET LOCAL ROLE axis_infra_signed_app;
SELECT set_config('axis.tenant_id','11111111-1111-4111-8111-111111111111',true);
SELECT set_config('axis.actor_id','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',true);
SELECT set_config('axis.context_id','signed-tenant-a-1',true);
SELECT set_config('axis.context_key_id','axis-live-ci-v1',true);
SELECT set_config('axis.context_signature',repeat('0',64),true);
DO $$ BEGIN
 IF axis_context_is_valid() IS NOT FALSE THEN RAISE EXCEPTION 'tampered HMAC accepted'; END IF;
 IF (SELECT count(*) FROM axis_infrastructure_graph_snapshots)<>0 THEN
  RAISE EXCEPTION 'tampered context bypassed RLS';
 END IF;
END $$;
COMMIT;

DO $$ BEGIN
 IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid=to_regclass('axis_infrastructure_graph_snapshots')) THEN
  RAISE EXCEPTION 'FORCE RLS missing on graph snapshots';
 END IF;
 IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid=to_regclass('axis_infrastructure_source_events')) THEN
  RAISE EXCEPTION 'FORCE RLS missing on source events';
 END IF;
 IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_infra_signed_app') THEN
  RAISE EXCEPTION 'signed application role bypasses RLS';
 END IF;
END $$;
-- Battery tables must use the same signed tenant context (not legacy app.* GUCs).
BEGIN;
SET LOCAL ROLE axis_infra_signed_app;
SELECT set_config('axis.tenant_id','11111111-1111-4111-8111-111111111111',true);
SELECT set_config('axis.actor_id','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',true);
SELECT set_config('axis.context_id','battery-live-tenant-a',true);
SELECT set_config('axis.context_key_id','axis-live-ci-v1',true);
SELECT set_config('axis.context_signature',encode(hmac(convert_to(
 '11111111-1111-4111-8111-111111111111|aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa|battery-live-tenant-a|axis-live-ci-v1','UTF8'),
 decode(repeat('5c',32),'hex'),'sha256'),'hex'),true);
INSERT INTO axis_battery_assets(tenant_id,asset_ref,identity_record)
VALUES ('11111111-1111-4111-8111-111111111111','battery-live-a','{"identity_state":"provisional"}'::jsonb);
DO $battery$ BEGIN
 IF (SELECT count(*) FROM axis_battery_assets WHERE asset_ref='battery-live-a')<>1 THEN
  RAISE EXCEPTION 'battery tenant A cannot read its own row';
 END IF;
END $battery$;
COMMIT;

BEGIN;
SET LOCAL ROLE axis_infra_signed_app;
SELECT set_config('axis.tenant_id','22222222-2222-4222-8222-222222222222',true);
SELECT set_config('axis.actor_id','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb',true);
SELECT set_config('axis.context_id','battery-live-tenant-b',true);
SELECT set_config('axis.context_key_id','axis-live-ci-v1',true);
SELECT set_config('axis.context_signature',encode(hmac(convert_to(
 '22222222-2222-4222-8222-222222222222|bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb|battery-live-tenant-b|axis-live-ci-v1','UTF8'),
 decode(repeat('5c',32),'hex'),'sha256'),'hex'),true);
DO $battery$ BEGIN
 IF (SELECT count(*) FROM axis_battery_assets WHERE asset_ref='battery-live-a')<>0 THEN
  RAISE EXCEPTION 'battery tenant B read tenant A row';
 END IF;
 BEGIN
  INSERT INTO axis_battery_assets(tenant_id,asset_ref,identity_record)
  VALUES ('11111111-1111-4111-8111-111111111111','battery-forged-a','{}'::jsonb);
  RAISE EXCEPTION 'battery cross-tenant insert unexpectedly succeeded';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
END $battery$;
INSERT INTO axis_battery_assets(tenant_id,asset_ref,identity_record)
VALUES ('22222222-2222-4222-8222-222222222222','battery-live-b','{}'::jsonb);
COMMIT;

DO $battery$ DECLARE t TEXT; BEGIN
 FOREACH t IN ARRAY ARRAY['axis_battery_assets','axis_battery_evidence','axis_battery_skill_runs','axis_battery_audit_events','axis_battery_regulatory_obligations'] LOOP
  IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid=to_regclass(t)) THEN
   RAISE EXCEPTION 'battery FORCE RLS missing on %',t;
  END IF;
 END LOOP;
END $battery$;

\echo 'LIVE SIGNED-CONTEXT POSTGRESQL TWO-TENANT RLS AND CROSS-TENANT WRITE-ISOLATION TESTS PASSED'


