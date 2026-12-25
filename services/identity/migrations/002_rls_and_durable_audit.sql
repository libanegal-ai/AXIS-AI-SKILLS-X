-- AXIS Identity RLS and durable tenant audit hardening migration 002.
-- PostgreSQL 15+. DBA/security review and non-owner app role required before deployment.
BEGIN;
CREATE OR REPLACE FUNCTION axis_current_tenant_id() RETURNS UUID LANGUAGE sql STABLE AS $$ SELECT NULLIF(current_setting('axis.tenant_id', true), '')::uuid $$;
CREATE OR REPLACE FUNCTION axis_current_actor_id() RETURNS UUID LANGUAGE sql STABLE AS $$ SELECT NULLIF(current_setting('axis.actor_id', true), '')::uuid $$;

-- External OIDC subject is mapped to a local AXIS account; never assume sub is an AXIS UUID.
CREATE TABLE IF NOT EXISTS axis_external_identities (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 issuer TEXT NOT NULL,
 subject TEXT NOT NULL,
 account_id UUID NOT NULL REFERENCES axis_accounts(id) ON DELETE RESTRICT,
 status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended','revoked')),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 last_authenticated_at TIMESTAMPTZ,
 UNIQUE (issuer, subject)
);
CREATE INDEX IF NOT EXISTS axis_external_identities_account_idx ON axis_external_identities(account_id);
REVOKE ALL ON axis_external_identities FROM PUBLIC;

-- Account and organisation reads are limited to self or the selected active tenant.
ALTER TABLE axis_accounts ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_accounts_tenant_read ON axis_accounts;
CREATE POLICY axis_accounts_tenant_read ON axis_accounts FOR SELECT
 USING (id = axis_current_actor_id() OR EXISTS (
   SELECT 1 FROM axis_tenant_memberships m
   WHERE m.account_id = axis_accounts.id AND m.tenant_id = axis_current_tenant_id() AND m.status = 'active'
 ));
DROP POLICY IF EXISTS axis_accounts_self_update ON axis_accounts;
CREATE POLICY axis_accounts_self_update ON axis_accounts FOR UPDATE
 USING (id = axis_current_actor_id()) WITH CHECK (id = axis_current_actor_id());

ALTER TABLE axis_organisations ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_organisations FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_organisations_tenant_read ON axis_organisations;
CREATE POLICY axis_organisations_tenant_read ON axis_organisations FOR SELECT
 USING (EXISTS (SELECT 1 FROM axis_tenants t WHERE t.organisation_id = axis_organisations.id AND t.id = axis_current_tenant_id()));

ALTER TABLE axis_role_permissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_role_permissions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_role_permissions_tenant_scope ON axis_role_permissions;
CREATE POLICY axis_role_permissions_tenant_scope ON axis_role_permissions
 USING (EXISTS (SELECT 1 FROM axis_roles r WHERE r.id = role_id AND (r.tenant_id = axis_current_tenant_id() OR r.tenant_id IS NULL)))
 WITH CHECK (EXISTS (SELECT 1 FROM axis_roles r WHERE r.id = role_id AND r.tenant_id = axis_current_tenant_id()));

ALTER TABLE axis_tenants ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_tenants FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_tenants_tenant_scope ON axis_tenants;
CREATE POLICY axis_tenants_tenant_scope ON axis_tenants USING (id = axis_current_tenant_id()) WITH CHECK (id = axis_current_tenant_id());

ALTER TABLE axis_tenant_memberships ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_tenant_memberships FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_memberships_tenant_scope ON axis_tenant_memberships;
CREATE POLICY axis_memberships_tenant_scope ON axis_tenant_memberships USING (tenant_id = axis_current_tenant_id()) WITH CHECK (tenant_id = axis_current_tenant_id());

ALTER TABLE axis_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_roles FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_roles_tenant_read ON axis_roles;
CREATE POLICY axis_roles_tenant_read ON axis_roles FOR SELECT USING (tenant_id = axis_current_tenant_id() OR tenant_id IS NULL);
DROP POLICY IF EXISTS axis_roles_tenant_write ON axis_roles;
CREATE POLICY axis_roles_tenant_write ON axis_roles FOR ALL USING (tenant_id = axis_current_tenant_id()) WITH CHECK (tenant_id = axis_current_tenant_id());

ALTER TABLE axis_membership_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_membership_roles FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_membership_roles_tenant_scope ON axis_membership_roles;
CREATE POLICY axis_membership_roles_tenant_scope ON axis_membership_roles USING (EXISTS (SELECT 1 FROM axis_tenant_memberships m WHERE m.id = membership_id AND m.tenant_id = axis_current_tenant_id())) WITH CHECK (EXISTS (SELECT 1 FROM axis_tenant_memberships m WHERE m.id = membership_id AND m.tenant_id = axis_current_tenant_id()));

ALTER TABLE axis_sessions ENABLE ROW LEVEL SECURITY;
-- Deliberately not FORCE: trusted SECURITY DEFINER identity functions must retain
-- account-wide recovery/audit semantics. The application role remains subject to RLS.
-- Keep table ownership and SECURITY DEFINER grants tightly restricted.

DROP POLICY IF EXISTS axis_sessions_actor_tenant_scope ON axis_sessions;
CREATE POLICY axis_sessions_actor_tenant_scope ON axis_sessions USING (account_id = axis_current_actor_id() AND (tenant_id IS NULL OR tenant_id = axis_current_tenant_id())) WITH CHECK (account_id = axis_current_actor_id() AND (tenant_id IS NULL OR tenant_id = axis_current_tenant_id()));

ALTER TABLE axis_password_reset_events ENABLE ROW LEVEL SECURITY;
-- Deliberately not FORCE: trusted SECURITY DEFINER identity functions must retain
-- account-wide recovery/audit semantics. The application role remains subject to RLS.
-- Keep table ownership and SECURITY DEFINER grants tightly restricted.

DROP POLICY IF EXISTS axis_password_reset_actor_scope ON axis_password_reset_events;
CREATE POLICY axis_password_reset_actor_scope ON axis_password_reset_events USING (account_id = axis_current_actor_id()) WITH CHECK (account_id = axis_current_actor_id());

ALTER TABLE axis_identity_audit_events ENABLE ROW LEVEL SECURITY;
-- Deliberately not FORCE: trusted SECURITY DEFINER identity functions must retain
-- account-wide recovery/audit semantics. The application role remains subject to RLS.
-- Keep table ownership and SECURITY DEFINER grants tightly restricted.

DROP POLICY IF EXISTS axis_identity_audit_tenant_actor_scope ON axis_identity_audit_events;
CREATE POLICY axis_identity_audit_tenant_actor_scope ON axis_identity_audit_events USING ((tenant_id IS NOT NULL AND tenant_id = axis_current_tenant_id()) OR (tenant_id IS NULL AND actor_account_id = axis_current_actor_id())) WITH CHECK ((tenant_id IS NOT NULL AND tenant_id = axis_current_tenant_id()) OR (tenant_id IS NULL AND actor_account_id = axis_current_actor_id()));

CREATE OR REPLACE FUNCTION axis_reject_audit_mutation() RETURNS TRIGGER LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'AXIS audit records are append-only'; END; $$;
DROP TRIGGER IF EXISTS axis_identity_audit_no_mutation ON axis_identity_audit_events;
CREATE TRIGGER axis_identity_audit_no_mutation BEFORE UPDATE OR DELETE ON axis_identity_audit_events FOR EACH ROW EXECUTE FUNCTION axis_reject_audit_mutation();

CREATE TABLE IF NOT EXISTS axis_tenant_audit_heads (
 tenant_id UUID PRIMARY KEY REFERENCES axis_tenants(id) ON DELETE RESTRICT,
 last_sequence BIGINT NOT NULL DEFAULT 0 CHECK (last_sequence >= 0),
 last_hash TEXT NOT NULL DEFAULT repeat('0',64)
);
ALTER TABLE axis_tenant_audit_heads ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_tenant_audit_heads FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_tenant_audit_heads_scope ON axis_tenant_audit_heads;
CREATE POLICY axis_tenant_audit_heads_scope ON axis_tenant_audit_heads
 USING (tenant_id = axis_current_tenant_id())
 WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE TABLE IF NOT EXISTS axis_tenant_audit_events (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 tenant_id UUID NOT NULL REFERENCES axis_tenants(id) ON DELETE RESTRICT,
 actor_id UUID REFERENCES axis_accounts(id) ON DELETE SET NULL,
 request_id TEXT NOT NULL CHECK (length(request_id) BETWEEN 1 AND 128),
 correlation_id TEXT NOT NULL CHECK (length(correlation_id) BETWEEN 1 AND 128),
 event_type TEXT NOT NULL CHECK (event_type ~ $event_type$^[a-z][a-z0-9._:-]{1,127}$event_type$),
 event_key TEXT NOT NULL CHECK (length(event_key) BETWEEN 1 AND 160),
 event_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
 sequence BIGINT NOT NULL,
 previous_hash TEXT NOT NULL CHECK (previous_hash ~ '^[0-9a-f]{64}$'),
 event_hash TEXT NOT NULL CHECK (event_hash ~ '^[0-9a-f]{64}$'),
 occurred_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 UNIQUE (tenant_id, sequence),
 UNIQUE (tenant_id, event_key)

);
CREATE INDEX IF NOT EXISTS axis_tenant_audit_events_time_idx ON axis_tenant_audit_events (tenant_id, occurred_at DESC);
ALTER TABLE axis_tenant_audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_tenant_audit_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_tenant_audit_events_scope ON axis_tenant_audit_events;
CREATE POLICY axis_tenant_audit_events_scope ON axis_tenant_audit_events USING (tenant_id = axis_current_tenant_id()) WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE OR REPLACE FUNCTION axis_assign_tenant_audit_chain() RETURNS TRIGGER
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE v_sequence BIGINT; v_previous TEXT; v_material TEXT;
BEGIN
 IF NEW.tenant_id IS DISTINCT FROM axis_current_tenant_id() THEN RAISE EXCEPTION 'audit tenant does not match transaction tenant context'; END IF;
 IF NEW.actor_id IS DISTINCT FROM axis_current_actor_id() THEN RAISE EXCEPTION 'audit actor does not match transaction actor context'; END IF;
 INSERT INTO axis_tenant_audit_heads (tenant_id) VALUES (NEW.tenant_id) ON CONFLICT (tenant_id) DO NOTHING;
 SELECT last_sequence, last_hash INTO v_sequence, v_previous FROM axis_tenant_audit_heads WHERE tenant_id = NEW.tenant_id FOR UPDATE;
 -- Serialize on the tenant head before checking replay keys. This prevents a
 -- BEFORE INSERT trigger from advancing the hash head for ON CONFLICT DO NOTHING.
 IF EXISTS (SELECT 1 FROM axis_tenant_audit_events
            WHERE tenant_id=NEW.tenant_id AND event_key=NEW.event_key) THEN
  RETURN NULL;
 END IF;
 NEW.sequence := v_sequence + 1;
 NEW.previous_hash := v_previous;
 v_material := NEW.tenant_id::text || '|' || NEW.sequence::text || '|' || NEW.previous_hash || '|' || COALESCE(NEW.actor_id::text,'') || '|' || NEW.request_id || '|' || NEW.correlation_id || '|' || NEW.event_type || '|' || NEW.event_payload::text || '|' || NEW.occurred_at::text;
 NEW.event_hash := encode(digest(convert_to(v_material,'UTF8'),'sha256'),'hex');
 UPDATE axis_tenant_audit_heads SET last_sequence=NEW.sequence,last_hash=NEW.event_hash WHERE tenant_id=NEW.tenant_id;
 RETURN NEW;
END; $$;
DROP TRIGGER IF EXISTS axis_tenant_audit_chain_before_insert ON axis_tenant_audit_events;
CREATE TRIGGER axis_tenant_audit_chain_before_insert BEFORE INSERT ON axis_tenant_audit_events FOR EACH ROW EXECUTE FUNCTION axis_assign_tenant_audit_chain();
DROP TRIGGER IF EXISTS axis_tenant_audit_no_mutation ON axis_tenant_audit_events;
CREATE TRIGGER axis_tenant_audit_no_mutation BEFORE UPDATE OR DELETE ON axis_tenant_audit_events FOR EACH ROW EXECUTE FUNCTION axis_reject_audit_mutation();
REVOKE ALL ON axis_tenant_audit_heads FROM PUBLIC;
REVOKE UPDATE, DELETE, TRUNCATE ON axis_tenant_audit_events FROM PUBLIC;
COMMIT;

-- Every request transaction: SET LOCAL-equivalent via set_config('axis.tenant_id', authenticated UUID, true)
-- and set_config('axis.actor_id', authenticated account UUID, true). Use non-owner role without BYPASSRLS.
-- Tenant IDs must come from verified identity + active membership, never request JSON.
-- Migration does not grant application permissions. Review SECURITY DEFINER ownership, grants,
-- connection-pool reset, all tenant-owned product tables, and global password reset semantics.
),
 event_key TEXT NOT NULL CHECK (length(event_key) BETWEEN 1 AND 160),
 event_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
 sequence BIGINT NOT NULL,
 previous_hash TEXT NOT NULL CHECK (previous_hash ~ '^[0-9a-f]{64}$'),
 event_hash TEXT NOT NULL CHECK (event_hash ~ '^[0-9a-f]{64}$'),
 occurred_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 UNIQUE (tenant_id, sequence)
);
CREATE INDEX IF NOT EXISTS axis_tenant_audit_events_time_idx ON axis_tenant_audit_events (tenant_id, occurred_at DESC);
ALTER TABLE axis_tenant_audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_tenant_audit_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_tenant_audit_events_scope ON axis_tenant_audit_events;
CREATE POLICY axis_tenant_audit_events_scope ON axis_tenant_audit_events USING (tenant_id = axis_current_tenant_id()) WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE OR REPLACE FUNCTION axis_assign_tenant_audit_chain() RETURNS TRIGGER
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE v_sequence BIGINT; v_previous TEXT; v_material TEXT;
BEGIN
 IF NEW.tenant_id IS DISTINCT FROM axis_current_tenant_id() THEN RAISE EXCEPTION 'audit tenant does not match transaction tenant context'; END IF;
 IF NEW.actor_id IS DISTINCT FROM axis_current_actor_id() THEN RAISE EXCEPTION 'audit actor does not match transaction actor context'; END IF;
 INSERT INTO axis_tenant_audit_heads (tenant_id) VALUES (NEW.tenant_id) ON CONFLICT (tenant_id) DO NOTHING;
 SELECT last_sequence, last_hash INTO v_sequence, v_previous FROM axis_tenant_audit_heads WHERE tenant_id = NEW.tenant_id FOR UPDATE;
 -- Serialize on the tenant head before checking replay keys. This prevents a
 -- BEFORE INSERT trigger from advancing the hash head for ON CONFLICT DO NOTHING.
 IF EXISTS (SELECT 1 FROM axis_tenant_audit_events
            WHERE tenant_id=NEW.tenant_id AND event_key=NEW.event_key) THEN
  RETURN NULL;
 END IF;
 NEW.sequence := v_sequence + 1;
 NEW.previous_hash := v_previous;
 v_material := NEW.tenant_id::text || '|' || NEW.sequence::text || '|' || NEW.previous_hash || '|' || COALESCE(NEW.actor_id::text,'') || '|' || NEW.request_id || '|' || NEW.correlation_id || '|' || NEW.event_type || '|' || NEW.event_payload::text || '|' || NEW.occurred_at::text;
 NEW.event_hash := encode(digest(convert_to(v_material,'UTF8'),'sha256'),'hex');
 UPDATE axis_tenant_audit_heads SET last_sequence=NEW.sequence,last_hash=NEW.event_hash WHERE tenant_id=NEW.tenant_id;
 RETURN NEW;
END; $$;
DROP TRIGGER IF EXISTS axis_tenant_audit_chain_before_insert ON axis_tenant_audit_events;
CREATE TRIGGER axis_tenant_audit_chain_before_insert BEFORE INSERT ON axis_tenant_audit_events FOR EACH ROW EXECUTE FUNCTION axis_assign_tenant_audit_chain();
DROP TRIGGER IF EXISTS axis_tenant_audit_no_mutation ON axis_tenant_audit_events;
CREATE TRIGGER axis_tenant_audit_no_mutation BEFORE UPDATE OR DELETE ON axis_tenant_audit_events FOR EACH ROW EXECUTE FUNCTION axis_reject_audit_mutation();
REVOKE ALL ON axis_tenant_audit_heads FROM PUBLIC;
REVOKE UPDATE, DELETE, TRUNCATE ON axis_tenant_audit_events FROM PUBLIC;
COMMIT;

-- Every request transaction: SET LOCAL-equivalent via set_config('axis.tenant_id', authenticated UUID, true)
-- and set_config('axis.actor_id', authenticated account UUID, true). Use non-owner role without BYPASSRLS.
-- Tenant IDs must come from verified identity + active membership, never request JSON.
-- Migration does not grant application permissions. Review SECURITY DEFINER ownership, grants,
-- connection-pool reset, all tenant-owned product tables, and global password reset semantics.
),
 event_key TEXT NOT NULL CHECK (length(event_key) BETWEEN 1 AND 160),
 sequence BIGINT NOT NULL,
 previous_hash TEXT NOT NULL CHECK (previous_hash ~ '^[0-9a-f]{64}$'),
 event_hash TEXT NOT NULL CHECK (event_hash ~ '^[0-9a-f]{64}$'),
 occurred_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 UNIQUE (tenant_id, sequence),
 UNIQUE (tenant_id, event_key)
);
CREATE INDEX IF NOT EXISTS axis_tenant_audit_events_time_idx ON axis_tenant_audit_events (tenant_id, occurred_at DESC);
ALTER TABLE axis_tenant_audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_tenant_audit_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_tenant_audit_events_scope ON axis_tenant_audit_events;
CREATE POLICY axis_tenant_audit_events_scope ON axis_tenant_audit_events USING (tenant_id = axis_current_tenant_id()) WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE OR REPLACE FUNCTION axis_assign_tenant_audit_chain() RETURNS TRIGGER
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE v_sequence BIGINT; v_previous TEXT; v_material TEXT;
BEGIN
 IF NEW.tenant_id IS DISTINCT FROM axis_current_tenant_id() THEN RAISE EXCEPTION 'audit tenant does not match transaction tenant context'; END IF;
 IF NEW.actor_id IS DISTINCT FROM axis_current_actor_id() THEN RAISE EXCEPTION 'audit actor does not match transaction actor context'; END IF;
 INSERT INTO axis_tenant_audit_heads (tenant_id) VALUES (NEW.tenant_id) ON CONFLICT (tenant_id) DO NOTHING;
 SELECT last_sequence, last_hash INTO v_sequence, v_previous FROM axis_tenant_audit_heads WHERE tenant_id = NEW.tenant_id FOR UPDATE;
 -- Serialize on the tenant head before checking replay keys. This prevents a
 -- BEFORE INSERT trigger from advancing the hash head for ON CONFLICT DO NOTHING.
 IF EXISTS (SELECT 1 FROM axis_tenant_audit_events
            WHERE tenant_id=NEW.tenant_id AND event_key=NEW.event_key) THEN
  RETURN NULL;
 END IF;
 NEW.sequence := v_sequence + 1;
 NEW.previous_hash := v_previous;
 v_material := NEW.tenant_id::text || '|' || NEW.sequence::text || '|' || NEW.previous_hash || '|' || COALESCE(NEW.actor_id::text,'') || '|' || NEW.request_id || '|' || NEW.correlation_id || '|' || NEW.event_type || '|' || NEW.event_payload::text || '|' || NEW.occurred_at::text;
 NEW.event_hash := encode(digest(convert_to(v_material,'UTF8'),'sha256'),'hex');
 UPDATE axis_tenant_audit_heads SET last_sequence=NEW.sequence,last_hash=NEW.event_hash WHERE tenant_id=NEW.tenant_id;
 RETURN NEW;
END; $$;
DROP TRIGGER IF EXISTS axis_tenant_audit_chain_before_insert ON axis_tenant_audit_events;
CREATE TRIGGER axis_tenant_audit_chain_before_insert BEFORE INSERT ON axis_tenant_audit_events FOR EACH ROW EXECUTE FUNCTION axis_assign_tenant_audit_chain();
DROP TRIGGER IF EXISTS axis_tenant_audit_no_mutation ON axis_tenant_audit_events;
CREATE TRIGGER axis_tenant_audit_no_mutation BEFORE UPDATE OR DELETE ON axis_tenant_audit_events FOR EACH ROW EXECUTE FUNCTION axis_reject_audit_mutation();
REVOKE ALL ON axis_tenant_audit_heads FROM PUBLIC;
REVOKE UPDATE, DELETE, TRUNCATE ON axis_tenant_audit_events FROM PUBLIC;
COMMIT;

-- Every request transaction: SET LOCAL-equivalent via set_config('axis.tenant_id', authenticated UUID, true)
-- and set_config('axis.actor_id', authenticated account UUID, true). Use non-owner role without BYPASSRLS.
-- Tenant IDs must come from verified identity + active membership, never request JSON.
-- Migration does not grant application permissions. Review SECURITY DEFINER ownership, grants,
-- connection-pool reset, all tenant-owned product tables, and global password reset semantics.
),
 event_key TEXT NOT NULL CHECK (length(event_key) BETWEEN 1 AND 160),
 event_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
 sequence BIGINT NOT NULL,
 previous_hash TEXT NOT NULL CHECK (previous_hash ~ '^[0-9a-f]{64}$'),
 event_hash TEXT NOT NULL CHECK (event_hash ~ '^[0-9a-f]{64}$'),
 occurred_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 UNIQUE (tenant_id, sequence)
);
CREATE INDEX IF NOT EXISTS axis_tenant_audit_events_time_idx ON axis_tenant_audit_events (tenant_id, occurred_at DESC);
ALTER TABLE axis_tenant_audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE axis_tenant_audit_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS axis_tenant_audit_events_scope ON axis_tenant_audit_events;
CREATE POLICY axis_tenant_audit_events_scope ON axis_tenant_audit_events USING (tenant_id = axis_current_tenant_id()) WITH CHECK (tenant_id = axis_current_tenant_id());

CREATE OR REPLACE FUNCTION axis_assign_tenant_audit_chain() RETURNS TRIGGER
LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE v_sequence BIGINT; v_previous TEXT; v_material TEXT;
BEGIN
 IF NEW.tenant_id IS DISTINCT FROM axis_current_tenant_id() THEN RAISE EXCEPTION 'audit tenant does not match transaction tenant context'; END IF;
 IF NEW.actor_id IS DISTINCT FROM axis_current_actor_id() THEN RAISE EXCEPTION 'audit actor does not match transaction actor context'; END IF;
 INSERT INTO axis_tenant_audit_heads (tenant_id) VALUES (NEW.tenant_id) ON CONFLICT (tenant_id) DO NOTHING;
 SELECT last_sequence, last_hash INTO v_sequence, v_previous FROM axis_tenant_audit_heads WHERE tenant_id = NEW.tenant_id FOR UPDATE;
 -- Serialize on the tenant head before checking replay keys. This prevents a
 -- BEFORE INSERT trigger from advancing the hash head for ON CONFLICT DO NOTHING.
 IF EXISTS (SELECT 1 FROM axis_tenant_audit_events
            WHERE tenant_id=NEW.tenant_id AND event_key=NEW.event_key) THEN
  RETURN NULL;
 END IF;
 NEW.sequence := v_sequence + 1;
 NEW.previous_hash := v_previous;
 v_material := NEW.tenant_id::text || '|' || NEW.sequence::text || '|' || NEW.previous_hash || '|' || COALESCE(NEW.actor_id::text,'') || '|' || NEW.request_id || '|' || NEW.correlation_id || '|' || NEW.event_type || '|' || NEW.event_payload::text || '|' || NEW.occurred_at::text;
 NEW.event_hash := encode(digest(convert_to(v_material,'UTF8'),'sha256'),'hex');
 UPDATE axis_tenant_audit_heads SET last_sequence=NEW.sequence,last_hash=NEW.event_hash WHERE tenant_id=NEW.tenant_id;
 RETURN NEW;
END; $$;
DROP TRIGGER IF EXISTS axis_tenant_audit_chain_before_insert ON axis_tenant_audit_events;
CREATE TRIGGER axis_tenant_audit_chain_before_insert BEFORE INSERT ON axis_tenant_audit_events FOR EACH ROW EXECUTE FUNCTION axis_assign_tenant_audit_chain();
DROP TRIGGER IF EXISTS axis_tenant_audit_no_mutation ON axis_tenant_audit_events;
CREATE TRIGGER axis_tenant_audit_no_mutation BEFORE UPDATE OR DELETE ON axis_tenant_audit_events FOR EACH ROW EXECUTE FUNCTION axis_reject_audit_mutation();
REVOKE ALL ON axis_tenant_audit_heads FROM PUBLIC;
REVOKE UPDATE, DELETE, TRUNCATE ON axis_tenant_audit_events FROM PUBLIC;
COMMIT;

-- Every request transaction: SET LOCAL-equivalent via set_config('axis.tenant_id', authenticated UUID, true)
-- and set_config('axis.actor_id', authenticated account UUID, true). Use non-owner role without BYPASSRLS.
-- Tenant IDs must come from verified identity + active membership, never request JSON.
-- Migration does not grant application permissions. Review SECURITY DEFINER ownership, grants,
-- connection-pool reset, all tenant-owned product tables, and global password reset semantics.
