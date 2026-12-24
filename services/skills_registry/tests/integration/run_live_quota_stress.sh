#!/usr/bin/env bash
set -euo pipefail
: "${PGHOST:=localhost}"
: "${PGPORT:=5432}"
: "${PGUSER:=postgres}"
: "${PGDATABASE:=axis_quota_stress}"
: "${PGPASSWORD:=postgres}"
export PGHOST PGPORT PGUSER PGDATABASE PGPASSWORD
psql -v ON_ERROR_STOP=1 -f services/skills_registry/tests/integration/live_quota_stress_setup.sql
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

run_call() {
  local tenant="$1" actor="$2" policy="$3" key="$4" output="$5"
  if ! psql -X -qAt -v ON_ERROR_STOP=1 \
    -c "SET ROLE axis_skills_app; SET axis.tenant_id='$tenant'; SET axis.actor_id='$actor'; SELECT reservation_status FROM axis_skill_quota_reserve('axis.concurrent','1.0.0','$key',repeat('a',64),100,'GBP','$policy'::uuid)" \
    >"$output" 2>"$output.err"; then
    echo "quota call failed for $key:"
    cat "$output.err"
    return 1
  fi
}

# Simultaneous duplicate idempotency requests: exactly one reservation, the rest replay.
pids=()
for n in $(seq -w 1 8); do
  run_call "11111111-1111-4111-8111-111111111111" \
    "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa" \
    "aaaaaaaa-0000-4000-8000-000000000001" \
    "same-idempotency-key-001" "$tmp/replay-$n" &
  pids+=("$!")
done
for pid_job in "${pids[@]}"; do wait "$pid_job"; done
first="$(cat "$tmp"/replay-* | awk '$0=="reserved"{n++} END{print n+0}')"
replays="$(cat "$tmp"/replay-* | awk '$0=="replay:reserved"{n++} END{print n+0}')"
if [ "$first" -ne 1 ] || [ "$replays" -ne 7 ]; then
  echo "expected 1 reservation/7 replays for duplicate idempotency; got $first/$replays"
  exit 1
fi


# Both tenants issue 16 unique reservations concurrently in the same burst.
pids=()
for tenant in a b; do
  if [ "$tenant" = a ]; then
    tid="11111111-1111-4111-8111-111111111111"
    aid="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
    pid="aaaaaaaa-0000-4000-8000-000000000001"
  else
    tid="22222222-2222-4222-8222-222222222222"
    aid="bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
    pid="bbbbbbbb-0000-4000-8000-000000000002"
  fi
  for n in $(seq -w 1 16); do
    run_call "$tid" "$aid" "$pid" "stress-$tenant-$n" "$tmp/$tenant-$n" &
    pids+=("$!")
  done
done
for pid_job in "${pids[@]}"; do wait "$pid_job"; done

for tenant in a b; do
  reserved="$(cat "$tmp/$tenant-"* | awk '$0=="reserved"{n++} END{print n+0}')"
  exceeded="$(cat "$tmp/$tenant-"* | awk '$0=="quota_exceeded"{n++} END{print n+0}')"
  if [ "$tenant" = a ]; then expected_reserved=6; expected_exceeded=10; else expected_reserved=5; expected_exceeded=11; fi
  if [ "$reserved" -ne "$expected_reserved" ] || [ "$exceeded" -ne "$expected_exceeded" ]; then
    echo "tenant $tenant expected $expected_reserved reserved/$expected_exceeded quota_exceeded; got $reserved/$exceeded"
    exit 1
  fi
done

# Force an INSERT failure after the SECURITY DEFINER function updates the budget.
# The exception is caught in a savepoint; the budget update must have rolled back.
psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
SET ROLE axis_skills_app;
SET axis.tenant_id='11111111-1111-4111-8111-111111111111';
SET axis.actor_id='cccccccc-cccc-4ccc-8ccc-cccccccccccc';
DO $axis$
DECLARE v_status text;
BEGIN
  BEGIN
    SELECT reservation_status INTO v_status
      FROM axis_skill_quota_reserve(
        'axis.concurrent','1.0.0','rollback-check-001',repeat('a',64),100,'GBP',
        'cccccccc-0000-4000-8000-000000000003'::uuid
      );
    RAISE EXCEPTION 'AXIS_TEST_EXPECTED_TRIGGER_FAILURE_NOT_RAISED';
  EXCEPTION WHEN OTHERS THEN
    IF SQLERRM='AXIS_TEST_EXPECTED_TRIGGER_FAILURE_NOT_RAISED' THEN
      RAISE;
    END IF;
    IF SQLERRM <> 'AXIS_TEST_FORCED_INSERT_FAILURE' THEN
      RAISE;
    END IF;
  END;
  IF EXISTS (
    SELECT 1 FROM axis_skill_quota_budgets
    WHERE tenant_id=axis_current_tenant_id()
      AND actor_id=axis_current_actor_id()
      AND currency='GBP'
      AND reserved_minor <> 0
  ) THEN
    RAISE EXCEPTION 'AXIS_TEST_QUOTA_BUDGET_NOT_ROLLED_BACK';
  END IF;
  IF EXISTS (
    SELECT 1 FROM axis_skill_quota_reservations
    WHERE tenant_id=axis_current_tenant_id()
      AND actor_id=axis_current_actor_id()
      AND idempotency_key='rollback-check-001'
  ) THEN
    RAISE EXCEPTION 'AXIS_TEST_RESERVATION_ROW_SURVIVED_ROLLBACK';
  END IF;
END $axis$;
SQL

# Recover after the injected transient failure: remove the fault and retry once.
psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
DROP TRIGGER axis_test_quota_insert_failure ON axis_skill_quota_reservations;
SET ROLE axis_skills_app;
SET axis.tenant_id='11111111-1111-4111-8111-111111111111';
SET axis.actor_id='cccccccc-cccc-4ccc-8ccc-cccccccccccc';
SELECT reservation_status
FROM axis_skill_quota_reserve(
  'axis.concurrent','1.0.0','rollback-check-001',repeat('a',64),100,'GBP',
  'cccccccc-0000-4000-8000-000000000003'::uuid
);
SQL

# Verify final accounting and tenant-scoped visibility through the non-owner app role.
for tenant in a b; do
  if [ "$tenant" = a ]; then tid="11111111-1111-4111-8111-111111111111"; aid="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"; else tid="22222222-2222-4222-8222-222222222222"; aid="bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"; fi
  actual="$(psql -X -qAt -v ON_ERROR_STOP=1 \
    -c "SET ROLE axis_skills_app; SET axis.tenant_id='$tid'; SET axis.actor_id='$aid'; SELECT reserved_minor || ':' || spent_minor || ':' || (SELECT count(*) FROM axis_skill_quota_reservations WHERE actor_id=axis_current_actor_id()) FROM axis_skill_quota_budgets WHERE tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id() AND currency='GBP'")"
  expected="500:0:5"
  if [ "$tenant" = a ]; then expected="700:0:7"; fi
  if [ "$actual" != "$expected" ]; then
    echo "tenant $tenant final quota accounting unexpected: $actual"
    exit 1
  fi
done
recovery="$(psql -X -qAt -v ON_ERROR_STOP=1 \
  -c "SET ROLE axis_skills_app; SET axis.tenant_id='11111111-1111-4111-8111-111111111111'; SET axis.actor_id='cccccccc-cccc-4ccc-8ccc-cccccccccccc'; SELECT reserved_minor || ':' || spent_minor || ':' || (SELECT count(*) FROM axis_skill_quota_reservations WHERE actor_id=axis_current_actor_id()) FROM axis_skill_quota_budgets WHERE tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id() AND currency='GBP'")"
if [ "$recovery" != "100:0:1" ]; then
  echo "recovery after injected transaction failure unexpected: $recovery"
  exit 1
fi
echo "LIVE POSTGRESQL CONCURRENT TENANT QUOTA, IDEMPOTENCY, ROLLBACK AND RECOVERY TESTS PASSED"
