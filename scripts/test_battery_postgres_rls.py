"""Disposable-PostgreSQL migration and signed-tenant RLS integration check.

This test creates only ephemeral local CI data and a throwaway HMAC key. It is
not a production provisioning or KMS integration test.
"""
from __future__ import annotations

import hashlib
import hmac
import os
from pathlib import Path
import uuid

import psycopg

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = (
    "services/identity/migrations/001_initial_identity_registry.sql",
    "services/identity/migrations/002_rls_and_durable_audit.sql",
    "services/identity/migrations/003_signed_tenant_context.sql",
    "services/battery_energy_integration/migrations/001_battery_energy_shared_evidence.sql",
    "services/battery_energy_repository/migrations/002_battery_energy_production.sql",
    "services/battery_energy_repository/migrations/003_signed_tenant_rls.sql",
)
TENANT_A = "11111111-1111-4111-8111-111111111111"
TENANT_B = "22222222-2222-4222-8222-222222222222"
ACTOR = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
KEY_ID = "ci-ephemeral-key"
SECRET = hashlib.sha256(b"AXIS disposable CI-only signing material").digest()


def signed_context(tenant_id: str, context_id: str) -> dict[str, str]:
    material = f"{tenant_id}|{ACTOR}|{context_id}|{KEY_ID}".encode()
    return {
        "axis.tenant_id": tenant_id,
        "axis.actor_id": ACTOR,
        "axis.context_id": context_id,
        "axis.context_key_id": KEY_ID,
        "axis.context_signature": hmac.new(SECRET, material, hashlib.sha256).hexdigest(),
    }


def main() -> None:
    dsn = os.environ.get("AXIS_TEST_DATABASE_URL")
    if not dsn:
        raise SystemExit("AXIS_TEST_DATABASE_URL is required")
    with psycopg.connect(dsn, autocommit=True) as admin:
        with admin.cursor() as cur:
            for migration in MIGRATIONS:
                cur.execute((ROOT / migration).read_text(encoding="utf-8"))

            cur.execute("""
                DO $$ BEGIN
                  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='axis_runtime_test') THEN
                    CREATE ROLE axis_runtime_test LOGIN NOSUPERUSER NOBYPASSRLS;
                  END IF;
                END $$;
            """)
            cur.execute("ALTER ROLE axis_runtime_test NOSUPERUSER NOBYPASSRLS")
            cur.execute("GRANT USAGE ON SCHEMA public TO axis_runtime_test")
            cur.execute("GRANT SELECT, INSERT ON axis_battery_assets TO axis_runtime_test")
            cur.execute("GRANT SELECT, INSERT ON axis_tenant_audit_events TO axis_runtime_test")
            cur.execute("GRANT EXECUTE ON FUNCTION axis_current_tenant_id() TO axis_runtime_test")
            cur.execute("GRANT EXECUTE ON FUNCTION axis_current_actor_id() TO axis_runtime_test")
            cur.execute(
                "INSERT INTO axis_context_signing_keys(key_id,secret,active) VALUES (%s,%s,TRUE)",
                (KEY_ID, SECRET),
            )
            cur.execute(
                "INSERT INTO axis_accounts(id,email,display_name,password_hash) VALUES (%s,'ci-actor@example.invalid','CI Actor','ci-only-placeholder-hash-not-authentication')",
                (ACTOR,),
            )
            cur.execute(
                "INSERT INTO axis_tenants(id,tenant_key,name) VALUES (%s,'axis-ci-tenant-a','CI Tenant A'),(%s,'axis-ci-tenant-b','CI Tenant B')",
                (TENANT_A, TENANT_B),
            )
            cur.execute(
                "INSERT INTO axis_battery_assets(tenant_id,asset_ref,identity_record) VALUES (%s,'asset-a','{}'::jsonb),(%s,'asset-b','{}'::jsonb)",
                (TENANT_A, TENANT_B),
            )
            cur.execute("""
                SELECT r.rolsuper, r.rolbypassrls,
                       EXISTS (
                         SELECT 1 FROM pg_class c JOIN pg_roles owner ON owner.oid=c.relowner
                         WHERE c.relname='axis_battery_assets' AND owner.rolname='axis_runtime_test'
                       )
                FROM pg_roles r WHERE r.rolname='axis_runtime_test'
            """)
            role_state = cur.fetchone()
            assert role_state == (False, False, False), f"unsafe runtime role: {role_state}"

    with psycopg.connect(dsn) as app:
        with app.transaction():
            with app.cursor() as cur:
                cur.execute("SET LOCAL ROLE axis_runtime_test")
                for name, value in signed_context(TENANT_A, "ci-context-a").items():
                    cur.execute("SELECT set_config(%s,%s,true)", (name, value))
                cur.execute("SELECT asset_ref FROM axis_battery_assets ORDER BY asset_ref")
                visible = [row[0] for row in cur.fetchall()]
                assert visible == ["asset-a"], f"tenant A isolation failed: {visible}"
                cur.execute(
                    """INSERT INTO axis_tenant_audit_events
                       (tenant_id,actor_id,request_id,correlation_id,event_type,event_key,event_payload)
                       VALUES (%s,%s,'ci-request','ci-correlation','battery.skill.executed','ci-event-a','{}'::jsonb)""",
                    (TENANT_A, ACTOR),
                )
                cur.execute(
                    """INSERT INTO axis_tenant_audit_events
                       (tenant_id,actor_id,request_id,correlation_id,event_type,event_key,event_payload)
                       VALUES (%s,%s,'ci-request','ci-correlation','battery.skill.executed','ci-event-a','{}'::jsonb)""",
                    (TENANT_A, ACTOR),
                )
                cur.execute("SELECT count(*), max(sequence) FROM axis_tenant_audit_events WHERE tenant_id=%s AND event_key='ci-event-a'", (TENANT_A,))
                audit_state = cur.fetchone()
                assert audit_state == (1, 1), f"audit idempotency/hash chain failed: {audit_state}"

        with app.transaction():
            with app.cursor() as cur:
                cur.execute("SET LOCAL ROLE axis_runtime_test")
                for name, value in signed_context(TENANT_B, "ci-context-b").items():
                    cur.execute("SELECT set_config(%s,%s,true)", (name, value))
                cur.execute("SELECT asset_ref FROM axis_battery_assets ORDER BY asset_ref")
                visible = [row[0] for row in cur.fetchall()]
                assert visible == ["asset-b"], f"tenant B isolation failed: {visible}"

        with app.transaction():
            with app.cursor() as cur:
                cur.execute("SET LOCAL ROLE axis_runtime_test")
                cur.execute("SELECT asset_ref FROM axis_battery_assets")
                assert cur.fetchall() == [], "unsigned context unexpectedly exposed tenant data"

        try:
            with app.transaction():
                with app.cursor() as cur:
                    cur.execute("SET LOCAL ROLE axis_runtime_test")
                    for name, value in signed_context(TENANT_A, "ci-context-deny").items():
                        cur.execute("SELECT set_config(%s,%s,true)", (name, value))
                    cur.execute(
                        "INSERT INTO axis_battery_assets(tenant_id,asset_ref) VALUES (%s,'cross-tenant-write')",
                        (TENANT_B,),
                    )
        except psycopg.errors.InsufficientPrivilege:
            pass
        else:
            raise AssertionError("cross-tenant insert was not rejected")

    print("PASS: six migrations applied; runtime role is non-owner/non-superuser/NOBYPASSRLS; signed tenant reads are isolated; unsigned reads are empty; cross-tenant writes are denied.")


if __name__ == "__main__":
    main()
