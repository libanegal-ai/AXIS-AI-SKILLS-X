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
  psql -X -qAt -v ON_ERROR_STOP=1 \
    -c "SET ROLE axis_skills_app" \
    -c "SELECT set_config('axis.tenant_id','$tenant',false)" \
    -c "SELECT set_config('axis.actor_id','$actor',false)" \
    -c "SELECT reservation_status FROM axis_skill_quota_reserve('axis.concurrent','1.0.0','$key',repeat('a',64),100,'GBP','$policy'::uuid)" \
    >"$output"
}

# Two independent tenants each issue 16 simultaneous unique reservations.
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
  done
  wait
  reserved="$(grep -hxc 'reserved' "$tmp/$tenant-"* 2>/dev/null | awk -F: '{s+=$NF} END{print s+0}')"
  exceeded="$(grep -hxc 'quota_exceeded' "$tmp/$tenant-"* 2>/dev/null | awk -F: '{s+=$NF} END{print s+0}')"
  if [ "$reserved" -ne 5 ] || [ "$exceeded" -ne 11 ]; then
    echo "tenant $tenant expected 5 reserved/11 quota_exceeded; got $reserved/$exceeded"
    exit 1
  fi
done

# Simultaneous duplicate idempotency requests: exactly one reservation, the rest replay.
for n in $(seq -w 1 8); do
  run_call "11111111-1111-4111-8111-111111111111" \
    "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa" \
    "aaaaaaaa-0000-4000-8000-000000000001" \
    "same-idempotency-key-001" "$tmp/replay-$n" &
done
wait
first="$(grep -hxc 'reserved' "$tmp"/replay-* 2>/dev/null | awk -F: '{s+=$NF} END{print s+0}')"
replays="$(grep -hxc 'replay:reserved' "$tmp"/replay-* 2>/dev/null | awk -F: '{s+=$NF} END{print s+0}')"
if [ "$first" -ne 1 ] || [ "$replays" -ne 7 ]; then
  echo "expected 1 reservation/7 replays for duplicate idempotency; got $first/$replays"
  exit 1
fi

# Verify final accounting and tenant-scoped visibility through the non-owner app role.
for tenant in a b; do
  if [ "$tenant" = a ]; then tid="11111111-1111-4111-8111-111111111111"; aid="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"; else tid="22222222-2222-4222-8222-222222222222"; aid="bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"; fi
  actual="$(psql -X -qAt -v ON_ERROR_STOP=1 \
    -c "SET ROLE axis_skills_app" \
    -c "SELECT set_config('axis.tenant_id','$tid',false)" \
    -c "SELECT set_config('axis.actor_id','$aid',false)" \
    -c "SELECT reserved_minor || ':' || spent_minor || ':' || (SELECT count(*) FROM axis_skill_quota_reservations) FROM axis_skill_quota_budgets WHERE tenant_id=axis_current_tenant_id() AND actor_id=axis_current_actor_id() AND currency='GBP'")"
  if [ "$actual" != "500:0:6" ]; then
    echo "tenant $tenant final quota accounting unexpected: $actual"
    exit 1
  fi
done
echo "LIVE POSTGRESQL CONCURRENT TENANT QUOTA, IDEMPOTENCY AND ACCOUNTING STRESS TESTS PASSED"
