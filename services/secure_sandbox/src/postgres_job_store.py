"""Tenant-scoped PostgreSQL store for durable sandbox jobs and recovery state."""
from __future__ import annotations
import json, re, uuid
from typing import Any, Callable, Mapping

_SHA = re.compile(r"^[a-f0-9]{64}$")
_KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")
_TERMINAL = {"succeeded", "failed", "timed_out"}

class SandboxJobStoreError(RuntimeError):
    pass

def _tenant(value: Any) -> str:
    try: return str(uuid.UUID(value))
    except (TypeError, ValueError, AttributeError):
        raise SandboxJobStoreError("tenant_id must be a UUID") from None

def _json(value: Any) -> str:
    try: return json.dumps(value, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError):
        raise SandboxJobStoreError("result must be finite JSON data") from None

class PostgresSandboxJobStore:
    """Adapter implementing broker get/reserve/complete plus stale-job recovery.

    transaction_for_tenant(tenant_id) must set trusted tenant context and return
    a DB connection. The role must be non-owner and must not BYPASSRLS.
    """
    def __init__(self, *, transaction_for_tenant: Callable,
                 audit_append: Callable | None = None):
        if not callable(transaction_for_tenant):
            raise TypeError("trusted tenant transaction adapter required")
        if audit_append is not None and not callable(audit_append):
            raise TypeError("audit_append must be callable")
        self.tx, self.audit = transaction_for_tenant, audit_append

    def get(self, tenant_id: str, idempotency_key: str):
        tenant = _tenant(tenant_id)
        if not isinstance(idempotency_key, str) or not _KEY.fullmatch(idempotency_key):
            raise SandboxJobStoreError("invalid idempotency key")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""SELECT job_id::text,tenant_id::text,idempotency_key,
                    actor_id::text,skill_id,skill_version,input_sha256,package_sha256,
                    status,result_json,execution_id,started_at,heartbeat_at,
                    reconciliation_attempts FROM axis_sandbox_jobs
                    WHERE tenant_id=%s AND idempotency_key=%s""", (tenant,idempotency_key))
                row = cur.fetchone()
                if row is None: return None
                keys=("job_id","tenant_id","idempotency_key","actor_id","skill_id",
                      "skill_version","input_sha256","package_sha256","status",
                      "result","execution_id","started_at","heartbeat_at",
                      "reconciliation_attempts")
                data=dict(zip(keys,row))
                if isinstance(data["result"],str):
                    data["result"]=json.loads(data["result"])
                return data
            finally: cur.close()

    def reserve(self, *, tenant_id: str, idempotency_key: str, input_sha256: str,
                package_sha256: str, skill_id: str, skill_version: str,
                actor_id: str | None = None) -> bool:
        tenant=_tenant(tenant_id)
        if not isinstance(idempotency_key,str) or not _KEY.fullmatch(idempotency_key):
            raise SandboxJobStoreError("invalid idempotency key")
        for name,digest in (("input_sha256",input_sha256),("package_sha256",package_sha256)):
            if not isinstance(digest,str) or not _SHA.fullmatch(digest):
                raise SandboxJobStoreError(name+" must be lowercase SHA-256")
        try: actor=str(uuid.UUID(actor_id)) if actor_id else tenant
        except (ValueError,TypeError): raise SandboxJobStoreError("actor_id must be UUID") from None
        for name,value in (("skill_id",skill_id),("skill_version",skill_version)):
            if not isinstance(value,str) or not value or len(value)>128:
                raise SandboxJobStoreError("invalid "+name)
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_sandbox_jobs
                    (tenant_id,idempotency_key,actor_id,skill_id,skill_version,
                     input_sha256,package_sha256,status)
                    VALUES(%s,%s,%s,%s,%s,%s,%s,'running')
                    ON CONFLICT(tenant_id,idempotency_key) DO NOTHING
                    RETURNING job_id""",
                    (tenant,idempotency_key,actor,skill_id,skill_version,input_sha256,package_sha256))
                row=cur.fetchone()
                if row and self.audit:
                    self.audit(conn,tenant,actor,{"event_type":"sandbox.job.reserved",
                        "job_id":str(row[0]),"idempotency_key":idempotency_key,
                        "skill_id":skill_id,"skill_version":skill_version})
                return row is not None
            finally: cur.close()

    def complete(self, tenant_id: str, idempotency_key: str, *, result: Mapping[str,Any],
                 status: str) -> None:
        tenant=_tenant(tenant_id)
        if status not in _TERMINAL or not isinstance(result,Mapping):
            raise SandboxJobStoreError("terminal status and result object are required")
        body=_json(dict(result))
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""UPDATE axis_sandbox_jobs SET status=%s,result_json=%s::jsonb,
                    execution_id=%s,completed_at=now(),heartbeat_at=now()
                    WHERE tenant_id=%s AND idempotency_key=%s AND status IN
                    ('running','reconciliation_required') RETURNING job_id,actor_id""",
                    (status,body,result.get("execution_id"),tenant,idempotency_key))
                row=cur.fetchone()
                if row and self.audit:
                    self.audit(conn,tenant,str(row[1]),{"event_type":"sandbox.job.completed",
                        "job_id":str(row[0]),"idempotency_key":idempotency_key,"status":status})
                if row is None:
                    cur.execute("SELECT status,result_json FROM axis_sandbox_jobs WHERE tenant_id=%s AND idempotency_key=%s",
                                (tenant,idempotency_key))
                    existing=cur.fetchone()
                    if existing is None: raise SandboxJobStoreError("sandbox job not found")
                    old_result=existing[1]
                    if isinstance(old_result,str): old_result=json.loads(old_result)
                    if existing[0] != status or old_result != dict(result):
                        raise SandboxJobStoreError("job is already terminal with a different result")
            finally: cur.close()

    def claim_stale(self, *, tenant_id: str, stale_seconds: int = 120,
                    lease_seconds: int = 60, limit: int = 50):
        """Mark stale running jobs for reconciliation; never resubmits execution."""
        tenant=_tenant(tenant_id)
        if isinstance(stale_seconds,bool) or not isinstance(stale_seconds,int) or not 1<=stale_seconds<=86400:
            raise SandboxJobStoreError("stale_seconds must be 1..86400")
        if isinstance(lease_seconds,bool) or not isinstance(lease_seconds,int) or not 1<=lease_seconds<=3600:
            raise SandboxJobStoreError("lease_seconds must be 1..3600")
        if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=200:
            raise SandboxJobStoreError("limit must be 1..200")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""WITH candidates AS (
                    SELECT job_id FROM axis_sandbox_jobs
                    WHERE tenant_id=%s AND
                      ((status='running' AND heartbeat_at < now()-(%s * interval '1 second'))
                       OR (status='reconciliation_required' AND
                           (reconciliation_lease_until IS NULL OR reconciliation_lease_until < now())))
                    ORDER BY heartbeat_at FOR UPDATE SKIP LOCKED LIMIT %s
                )
                UPDATE axis_sandbox_jobs j SET status='reconciliation_required',
                    reconciliation_lease_until=now()+(%s * interval '1 second'),
                    reconciliation_attempts=reconciliation_attempts+1
                FROM candidates c WHERE j.job_id=c.job_id
                RETURNING j.job_id::text,j.idempotency_key,j.skill_id,j.skill_version,
                    j.input_sha256,j.package_sha256,j.execution_id,j.reconciliation_attempts""",
                    (tenant,stale_seconds,limit,lease_seconds))
                rows=cur.fetchall()
                return [dict(zip(("job_id","idempotency_key","skill_id","skill_version",
                    "input_sha256","package_sha256","execution_id","reconciliation_attempts"),row))
                    for row in rows]
            finally: cur.close()
