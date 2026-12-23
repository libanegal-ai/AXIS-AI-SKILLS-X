\set ON_ERROR_STOP on
-- Synthetic-only integration fixture. No third-party datasets or vehicle records.
CREATE ROLE axis_domain_app NOLOGIN;
CREATE TABLE axis_accounts (id uuid PRIMARY KEY);
CREATE TABLE axis_tenants (id uuid PRIMARY KEY);
CREATE OR REPLACE FUNCTION axis_current_tenant_id()
RETURNS uuid LANGUAGE sql STABLE AS $$
  SELECT nullif(current_setting('axis.tenant_id', true), '')::uuid
$$;
CREATE OR REPLACE FUNCTION axis_current_actor_id()
RETURNS uuid LANGUAGE sql STABLE AS $$
  SELECT nullif(current_setting('axis.actor_id', true), '')::uuid
$$;

INSERT INTO axis_accounts VALUES ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');
INSERT INTO axis_accounts VALUES ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb');
INSERT INTO axis_tenants VALUES ('11111111-1111-4111-8111-111111111111');
INSERT INTO axis_tenants VALUES ('22222222-2222-4222-8222-222222222222');

\i services/road_asset_identity/migrations/001_road_asset_identity.sql
\i services/road_asset_identity/migrations/002_vehicle_configuration_lifecycle.sql
\i services/road_data_repository/migrations/003_road_data_repository.sql
\i services/skills_registry/migrations/004_skill_registry.sql

GRANT USAGE ON SCHEMA public TO axis_domain_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON
  axis_road_assets, axis_road_configurations, axis_road_components,
  axis_road_component_events, axis_road_data_batches,
  axis_road_data_observations, axis_road_evidence_ledger,
  axis_skill_registry_versions
TO axis_domain_app;

SET ROLE axis_domain_app;
SELECT set_config('axis.tenant_id','11111111-1111-4111-8111-111111111111',false);
SELECT set_config('axis.actor_id','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',false);

INSERT INTO axis_road_assets
 (tenant_id,asset_ref,asset_type,identity_record,record_sha256,created_by)
VALUES
 ('11111111-1111-4111-8111-111111111111','veh-live-001','passenger_vehicle',
  '{"source":"synthetic-test"}',repeat('a',64),'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');

INSERT INTO axis_road_configurations
 (tenant_id,asset_ref,configuration_ref,configuration,configuration_sha256,
  provenance,provenance_sha256,created_by)
VALUES
 ('11111111-1111-4111-8111-111111111111','veh-live-001','cfg-live-001',
  '{"powertrain":"battery_electric"}',repeat('b',64),
  '{"source":"synthetic-test"}',repeat('c',64),'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');

INSERT INTO axis_road_components
 (tenant_id,component_ref,asset_ref,component_type,lifecycle_state,
  provenance,provenance_sha256,created_by)
VALUES
 ('11111111-1111-4111-8111-111111111111','component-live-001','veh-live-001',
  'traction-battery','installed','{"source":"synthetic-test"}',repeat('d',64),
  'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');

INSERT INTO axis_road_component_events
 (tenant_id,event_ref,asset_ref,component_ref,event_type,occurred_at,
  details,details_sha256,provenance,provenance_sha256,created_by)
VALUES
 ('11111111-1111-4111-8111-111111111111','event-live-001','veh-live-001',
  'component-live-001','installed',now(),'{"test":true}',repeat('e',64),
  '{"source":"synthetic-test"}',repeat('f',64),
  'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');

INSERT INTO axis_road_data_batches
 (tenant_id,request_id,asset_ref,purpose,source_metadata,permission_metadata,
  payload_sha256,quality_summary,engine_version,created_by)
VALUES
 ('11111111-1111-4111-8111-111111111111','batch-live-001','veh-live-001',
  'vehicle_intelligence','{"source":"synthetic"}','{"status":"test_fixture"}',
  repeat('1',64),'{"received":1}','0.1.0',
  'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');

INSERT INTO axis_road_data_observations
 (tenant_id,request_id,observation_index,observation)
VALUES
 ('11111111-1111-4111-8111-111111111111','batch-live-001',0,
  '{"field":"odometer","value":100,"unit":"km"}');

INSERT INTO axis_road_evidence_ledger
 (tenant_id,evidence_ref,request_id,asset_ref,evidence_type,object_key,
  sha256,provenance,permission_ref,created_by)
VALUES
 ('11111111-1111-4111-8111-111111111111','evidence-live-001',
  'batch-live-001','veh-live-001','test_record','synthetic/test-object',
  repeat('2',64),'{"source":"synthetic-test"}','synthetic-permission',
  'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');

INSERT INTO axis_skill_registry_versions
 (tenant_id,skill_id,skill_version,manifest_version,manifest_json,
  manifest_sha256,package_sha256,source_commit,lifecycle_status,created_by)
VALUES
 ('11111111-1111-4111-8111-111111111111','axis.synthetic.integration','0.1.0',
  '1.0.0','{"skill":{"id":"axis.synthetic.integration"}}',
  repeat('3',64),repeat('4',64),repeat('5',40),'draft',
  'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');

DO $$
BEGIN
 IF (SELECT count(*) FROM axis_road_assets) <> 1 THEN RAISE EXCEPTION 'tenant A asset read failed'; END IF;
 IF (SELECT count(*) FROM axis_road_configurations) <> 1 THEN RAISE EXCEPTION 'tenant A configuration read failed'; END IF;
 IF (SELECT count(*) FROM axis_road_components) <> 1 THEN RAISE EXCEPTION 'tenant A component read failed'; END IF;
 IF (SELECT count(*) FROM axis_road_component_events) <> 1 THEN RAISE EXCEPTION 'tenant A lifecycle read failed'; END IF;
 IF (SELECT count(*) FROM axis_road_data_batches) <> 1 THEN RAISE EXCEPTION 'tenant A batch read failed'; END IF;
 IF (SELECT count(*) FROM axis_road_data_observations) <> 1 THEN RAISE EXCEPTION 'tenant A observation read failed'; END IF;
 IF (SELECT count(*) FROM axis_road_evidence_ledger) <> 1 THEN RAISE EXCEPTION 'tenant A evidence read failed'; END IF;
 IF (SELECT count(*) FROM axis_skill_registry_versions) <> 1 THEN RAISE EXCEPTION 'tenant A registry read failed'; END IF;
END $$;

SELECT set_config('axis.tenant_id','22222222-2222-4222-8222-222222222222',false);
DO $$
BEGIN
 IF (SELECT count(*) FROM axis_road_assets) <> 0 THEN RAISE EXCEPTION 'asset RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_road_configurations) <> 0 THEN RAISE EXCEPTION 'configuration RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_road_components) <> 0 THEN RAISE EXCEPTION 'component RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_road_component_events) <> 0 THEN RAISE EXCEPTION 'lifecycle RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_road_data_batches) <> 0 THEN RAISE EXCEPTION 'batch RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_road_data_observations) <> 0 THEN RAISE EXCEPTION 'observation RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_road_evidence_ledger) <> 0 THEN RAISE EXCEPTION 'evidence RLS isolation failed'; END IF;
 IF (SELECT count(*) FROM axis_skill_registry_versions) <> 0 THEN RAISE EXCEPTION 'registry RLS isolation failed'; END IF;
END $$;
RESET ROLE;

DO $$
DECLARE t text;
BEGIN
 FOREACH t IN ARRAY ARRAY[
  'axis_road_assets','axis_road_configurations','axis_road_components',
  'axis_road_component_events','axis_road_data_batches',
  'axis_road_data_observations','axis_road_evidence_ledger',
  'axis_skill_registry_versions'
 ] LOOP
  IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid=to_regclass(t)) THEN
   RAISE EXCEPTION 'FORCE RLS missing for %',t;
  END IF;
 END LOOP;
 IF (SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname='axis_domain_app') THEN
  RAISE EXCEPTION 'application role bypasses RLS';
 END IF;
END $$;

SET ROLE axis_domain_app;
SELECT set_config('axis.tenant_id','11111111-1111-4111-8111-111111111111',false);
DO $$
BEGIN
 BEGIN
  UPDATE axis_road_assets SET identity_record='{"mutated":true}'
   WHERE tenant_id='11111111-1111-4111-8111-111111111111' AND asset_ref='veh-live-001';
  RAISE EXCEPTION 'road asset immutability trigger did not reject update';
 EXCEPTION WHEN raise_exception THEN
  IF SQLERRM='road asset immutability trigger did not reject update' THEN RAISE; END IF;
 END;
 BEGIN
  DELETE FROM axis_skill_registry_versions
   WHERE tenant_id='11111111-1111-4111-8111-111111111111'
     AND skill_id='axis.synthetic.integration' AND skill_version='0.1.0';
  RAISE EXCEPTION 'skill registry immutability trigger did not reject delete';
 EXCEPTION WHEN raise_exception THEN
  IF SQLERRM='skill registry immutability trigger did not reject delete' THEN RAISE; END IF;
 END;
END $$;
RESET ROLE;
\echo 'LIVE ROAD + SKILLS REGISTRY MIGRATIONS, RLS, APPEND-ONLY AND SYNTHETIC DATA TESTS PASSED'
