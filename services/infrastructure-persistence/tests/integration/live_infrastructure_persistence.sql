\\set ON_ERROR_STOP on
-- CI-only tenant context shim. Production MUST use signed identity context.
DO $$
BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='axis_infra_app') THEN
   CREATE ROLE axis_infra_app NOLOGIN NOSUPERUSER NOBYPASSRLS;
 END IF;
END $$;

CREATE OR REPLACE FUNCTION axis_current_tenant_id()
RETURNS uuid LANGUAGE sql STABLE AS $$
 SELECT nullif(current_setting('axis.tenant_id', true), '')::uuid
$$;

\\i services/infrastructure-persistence/migrations/001_infrastructure_snapshots_and_events.sql

GRANT USAGE ON SCHEMA public TO axis_infra_app;
GRANT SELECT, INSERT ON axis_infrastructure_graph_snapshots TO axis_infra_app;
GRANT SELECT, INSERT ON axis_infrastructure_source_events TO axis_infra_app;

SET ROLE axis_infra_app;
SELECT set_config('axis.tenant_id','11111111-1111-4111-8111-111111111111',false);

INSERT INTO axis_infrastructure_graph_snapshots
 (tenant_id,graph_sha256,graph_json,source_record_count)
VALUES
 ('11111111-1111-4111-8111-111111111111',repeat('a',64),
  '{"tenant_ref":"11111111-1111-4111-8111-111111111111","nodes":["asset-a"],"edges":[]}'::jsonb,1);

INSERT INTO axis_infrastructure_source_events
 (tenant_id,source_ref,event_id,idempotency_key,event_type,asset_ref,observed_at,event_json,payload_sha256)
VALUES
 ('11111111-1111-4111-8111-111111111111','source-a','event-a','idem-a','telemetry.snapshot','asset-a',
  '2026-12-24T10:00:00Z','{"payload":{"temperature":22.5}}'::jsonb,repeat('b',64));

DO $$
BEGIN
 IF (SELECT count(*) FROM axis_infrastructure_graph_snapshots)<>1 THEN
   RAISE EXCEPTION 'tenant A graph read failed';
 END IF;
 IF (SELECT count(*) FROM axis_infrastructure_source_events)<>1 THEN
   RAISE EXCEPTION 'tenant A event read failed';
 END IF;
END $$;

-- Replaying an identical idempotency key must not create a second row.
INSERT INTO axis_infrastructure_source_events
 (tenant_id,source_ref,event_id,idempotency_key,event_type,asset_ref,observed_at,event_json,payload_sha256)
VALUES
 ('11111111-1111-4111-8111-111111111111','source-a','event-a-replay','idem-a','telemetry.snapshot','asset-a',
  '2026-12-24T10:00:00Z','{"payload":{"temperature":22.5}}'::jsonb,repeat('b',64))
ON CONFLICT (tenant_id,source_ref,idempotency_key) DO NOTHING;

DO $$
BEGIN
 IF (SELECT count(*) FROM axis_infrastructure_source_events)<>1 THEN
   RAISE EXCEPTION 'idempotency replay inserted duplicate event';
 END IF;
END $$;

-- Tenant B cannot read tenant A data.
SELECT set_config('axis.tenant_id','22222222-2222-4222-8222-222222222222',false);
DO $$
BEGIN
 IF (SELECT count(*) FROM axis_infrastructure_graph_snapshots)<>0 THEN
   RAISE EXCEPTION 'graph RLS isolation failed';
 END IF;
 IF (SELECT count(*) FROM axis_infrastructure_source_events)<>0 THEN
   RAISE EXCEPTION 'event RLS isolation failed';
 END IF;
END $$;

-- Tenant B cannot insert a row claiming tenant A.
DO $$
BEGIN
 BEGIN
  INSERT INTO axis_infrastructure_source_events
   (tenant_id,source_ref,event_id,idempotency_key,event_type,asset_ref,observed_at,event_json,payload_sha256)
  VALUES
   ('11111111-1111-4111-8111-111111111111','source-b','event-b','idem-b','telemetry.snapshot','asset-b',
    '2026-12-24T10:00:00Z','{"payload":{}}'::jsonb,repeat('c',64));
  RAISE EXCEPTION 'cross-tenant insert unexpectedly succeeded';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
END $$;

-- Tenant B can write only within its own tenant.
INSERT INTO axis_infrastructure_graph_snapshots
 (tenant_id,graph_sha256,graph_json,source_record_count)
VALUES
 ('22222222-2222-4222-8222-222222222222',repeat('d',64),
  '{"tenant_ref":"22222222-2222-4222-8222-222222222222","nodes":["asset-b"],"edges":[]}'::jsonb,1);

RESET ROLE;
DO $$
BEGIN
 IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid=to_regclass('axis_infrastructure_graph_snapshots')) THEN
   RAISE EXCEPTION 'FORCE RLS missing on graph snapshots';
 END IF;
 IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid=to_regclass('axis_infrastructure_source_events')) THEN
   RAISE EXCEPTION 'FORCE RLS missing on source events';
 END IF;
 IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_infra_app') THEN
   RAISE EXCEPTION 'application role must not bypass RLS';
 END IF;
END $$;
\\echo 'LIVE INFRASTRUCTURE POSTGRESQL PERSISTENCE, IDEMPOTENCY AND TENANT-RLS TESTS PASSED'
