"""Tenant-scoped durable dispatch and backend execution ledger.

This repository persists a dispatch intent in the same transaction as job
reservation. It does not launch containers and does not claim exactly-once
execution. A trusted controller must call backend create_or_get(job_id, ...)
idempotently and persist the returned backend record before acknowledging.
"""
from __future__ import annotations
import hashlib, json, re, uuid
from typing import Any, Callable, Mapping

_SHA = re.compile(r"^[a-f0-9]{64}$")
_KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")

class ExecutionControllerStoreError(RuntimeError):
    pass

def _uuid(value: Any, field: str) -> str:
    try:
        return str(uuid.UUID(value))
    except (TypeError, ValueError, AttributeError):
        raise ExecutionControllerStoreError(field + " must be a UUID") from None

def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError):
        raise ExecutionControllerStoreError("execution payload must be finite JSON") from None

class PostgresExecutionControllerStore:
    """PostgreSQL adapter; transaction_for_tenant must set trusted tenant context.

    The DB role must be a non-owner without BYPASSRLS. Audit append receives
    (connection, tenant_id, actor_id, event) and must use the same transaction.
    """
    def __init__(self, *, transaction_for_tenant: Callable,
                 audit_append: Callable):
        if not callable(transaction_for_tenant) or not callable(audit_append):
            raise TypeError("trusted tenant transaction and audit adapters are required")
        self.tx, self.audit = transaction_for_tenant, audit_append

    def reserve_and_enqueue(self, *, tenant_id: str, actor_id: str,
                            idempotency_key: str, skill_id: str, skill_version: str,
                            input_payload: Mapping[str, Any], input_sha256: str,
                            package_sha256: str, execution_spec: Mapping[str, Any]) -> dict:
        tenant=_uuid(tenant_id,"tenant_id"); actor=_uuid(actor_id,"actor_id")
        if not isinstance(idempotency_key,str) or not _KEY.fullmatch(idempotency_key):
            raise ExecutionControllerStoreError("invalid idempotency_key")
        for field,value in (("input_sha256",input_sha256),("package_sha256",package_sha256)):
            if not isinstance(value,str) or not _SHA.fullmatch(value):
                raise ExecutionControllerStoreError(field+" must be lowercase SHA-256")
        for field,value in (("skill_id",skill_id),("skill_version",skill_version)):
            if not isinstance(value,str) or not value or len(value)>128:
                raise ExecutionControllerStoreError("invalid "+field)
        if not isinstance(input_payload,Mapping) or not isinstance(execution_spec,Mapping):
            raise ExecutionControllerStoreError("input_payload and execution_spec must be objects")
        input_bytes=_canonical(dict(input_payload))
        if hashlib.sha256(input_bytes).hexdigest()!=input_sha256:
            raise ExecutionControllerStoreError("input digest does not match canonical input")
        spec=dict(execution_spec)
        spec_digest=hashlib.sha256(_canonical(spec)).hexdigest()
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_sandbox_jobs
                    (tenant_id,idempotency_key,actor_id,skill_id,skill_version,
                     input_sha256,package_sha256,status)
                    VALUES(%s,%s,%s,%s,%s,%s,%s,'running')
                    ON CONFLICT(tenant_id,idempotency_key) DO NOTHING
                    RETURNING job_id::text""",
                    (tenant,idempotency_key,actor,skill_id,skill_version,input_sha256,package_sha256))
                row=cur.fetchone()
                if row is None:
                    cur.execute("""SELECT job_id::text,actor_id::text,skill_id,skill_version,
                        input_sha256,package_sha256,status FROM axis_sandbox_jobs
                        WHERE tenant_id=%s AND idempotency_key=%s""",(tenant,idempotency_key))
                    old=cur.fetchone()
                    if old is None:
                        raise ExecutionControllerStoreError("idempotency conflict could not be resolved")
                    if (str(old[1]),old[2],old[3],old[4].strip(),old[5].strip()) != (
                        actor,skill_id,skill_version,input_sha256,package_sha256):
                        raise ExecutionControllerStoreError("idempotency key is bound to a different execution")
                    cur.execute("""SELECT payload_json FROM axis_sandbox_dispatch_outbox
                        WHERE tenant_id=%s AND job_id=%s::uuid
                          AND event_type='sandbox.execution.dispatch'""",(tenant,old[0]))
                    prior_event=cur.fetchone()
                    if prior_event is None:
                        raise ExecutionControllerStoreError("existing job has no controller-owned dispatch record")
                    prior_payload=prior_event[0] if isinstance(prior_event[0],dict) else json.loads(prior_event[0])
                    if prior_payload.get("execution_spec_sha256")!=spec_digest:
                        raise ExecutionControllerStoreError("idempotency key is bound to a different execution specification")
                    cur.execute("""SELECT backend_record_id::text,status,backend_execution_id
                        FROM axis_sandbox_backend_executions WHERE tenant_id=%s AND job_id=%s::uuid""",
                        (tenant,old[0]))
                    existing=cur.fetchone()
                    return {"job_id":old[0],"created":False,"status":old[6],
                            "backend_execution":None if existing is None else
                            {"record_id":existing[0],"status":existing[1],"execution_id":existing[2]}}
                job_id=row[0]
                payload={"job_id":job_id,"tenant_id":tenant,"actor_id":actor,
                    "skill_id":skill_id,"skill_version":skill_version,
                    "input_sha256":input_sha256,"package_sha256":package_sha256,
                    "execution_spec":spec,"execution_spec_sha256":spec_digest}
                cur.execute("""INSERT INTO axis_sandbox_dispatch_outbox
                    (tenant_id,job_id,event_type,payload_json)
                    VALUES(%s,%s::uuid,'sandbox.execution.dispatch',%s::jsonb)""",
                    (tenant,job_id,json.dumps(payload,sort_keys=True,separators=(",",":"))))
                self.audit(conn,tenant,actor,{"event_type":"sandbox.execution.reserved",
                    "job_id":job_id,"idempotency_key":idempotency_key,
                    "skill_id":skill_id,"skill_version":skill_version,
                    "execution_spec_sha256":spec_digest})
                return {"job_id":job_id,"created":True,"status":"running",
                        "execution_spec_sha256":spec_digest}
            finally:
                cur.close()

    def claim_dispatch(self, *, tenant_id: str, limit: int = 20,
                       lease_seconds: int = 60) -> list[dict]:
        tenant=_uuid(tenant_id,"tenant_id")
        if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=100:
            raise ExecutionControllerStoreError("limit must be 1..100")
        if isinstance(lease_seconds,bool) or not isinstance(lease_seconds,int) or not 1<=lease_seconds<=3600:
            raise ExecutionControllerStoreError("lease_seconds must be 1..3600")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""WITH candidates AS (
                    SELECT outbox_id FROM axis_sandbox_dispatch_outbox
                    WHERE tenant_id=%s AND available_at<=now()
                      AND (status='pending' OR (status='leased' AND lease_until<now()))
                    ORDER BY created_at FOR UPDATE SKIP LOCKED LIMIT %s
                )
                UPDATE axis_sandbox_dispatch_outbox o SET status='leased',
                    lease_until=now()+(%s * interval '1 second'),attempts=attempts+1
                FROM candidates c WHERE o.outbox_id=c.outbox_id
                RETURNING o.outbox_id::text,o.job_id::text,o.payload_json,o.attempts""",
                    (tenant,limit,lease_seconds))
                rows=cur.fetchall()
                result=[]
                for row in rows:
                    payload=row[2] if isinstance(row[2],dict) else json.loads(row[2])
                    result.append({"outbox_id":row[0],"job_id":row[1],
                                   "payload":payload,"attempts":row[3]})
                return result
            finally:
                cur.close()

    def record_backend_acceptance(self, *, tenant_id: str, actor_id: str,
                                  job_id: str, backend_execution_id: str,
                                  execution_spec_sha256: str) -> None:
        tenant=_uuid(tenant_id,"tenant_id"); actor=_uuid(actor_id,"actor_id")
        job=_uuid(job_id,"job_id")
        if not isinstance(backend_execution_id,str) or not backend_execution_id or len(backend_execution_id)>256:
            raise ExecutionControllerStoreError("invalid backend_execution_id")
        if not isinstance(execution_spec_sha256,str) or not _SHA.fullmatch(execution_spec_sha256):
            raise ExecutionControllerStoreError("invalid execution_spec_sha256")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_sandbox_backend_executions
                    (tenant_id,job_id,backend_execution_id,status,execution_spec_sha256)
                    VALUES(%s,%s::uuid,%s,'accepted',%s)
                    ON CONFLICT(tenant_id,job_id) DO NOTHING
                    RETURNING backend_record_id::text""",
                    (tenant,job,backend_execution_id,execution_spec_sha256))
                row=cur.fetchone()
                if row is None:
                    cur.execute("""SELECT backend_execution_id,execution_spec_sha256
                        FROM axis_sandbox_backend_executions
                        WHERE tenant_id=%s AND job_id=%s::uuid""",(tenant,job))
                    old=cur.fetchone()
                    if old is None or old[0]!=backend_execution_id or old[1].strip()!=execution_spec_sha256:
                        raise ExecutionControllerStoreError("job already has a different backend execution")
                cur.execute("""UPDATE axis_sandbox_jobs SET execution_id=%s,heartbeat_at=now()
                    WHERE tenant_id=%s AND job_id=%s::uuid
                      AND status IN ('running','reconciliation_required')""",
                    (backend_execution_id,tenant,job))
                if cur.rowcount != 1:
                    raise ExecutionControllerStoreError("job is missing or no longer dispatchable")
                self.audit(conn,tenant,actor,{"event_type":"sandbox.backend.accepted",
                    "job_id":job,"backend_execution_id":backend_execution_id,
                    "execution_spec_sha256":execution_spec_sha256})
            finally:
                cur.close()

    def acknowledge_dispatch(self, *, tenant_id: str, outbox_id: str) -> None:
        tenant=_uuid(tenant_id,"tenant_id"); oid=_uuid(outbox_id,"outbox_id")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""UPDATE axis_sandbox_dispatch_outbox SET status='delivered',
                    delivered_at=now(),lease_until=NULL
                    WHERE tenant_id=%s AND outbox_id=%s::uuid AND status='leased'""",(tenant,oid))
                if cur.rowcount != 1:
                    raise ExecutionControllerStoreError("dispatch lease is missing or expired")
            finally:
                cur.close()


    def get_backend_execution(self, *, tenant_id: str, job_id: str) -> dict | None:
        tenant=_uuid(tenant_id,"tenant_id"); job=_uuid(job_id,"job_id")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""SELECT backend_record_id::text,backend_execution_id,status,
                    execution_spec_sha256,output_json,output_sha256,cleanup_confirmed
                    FROM axis_sandbox_backend_executions
                    WHERE tenant_id=%s AND job_id=%s::uuid""",(tenant,job))
                row=cur.fetchone()
                if row is None: return None
                output=row[4]
                if isinstance(output,str): output=json.loads(output)
                return {"record_id":row[0],"execution_id":row[1],"status":row[2],
                    "execution_spec_sha256":row[3].strip(),"output":output,
                    "output_sha256":row[5].strip() if row[5] else None,
                    "cleanup_confirmed":row[6]}
            finally: cur.close()

    def record_backend_result(self, *, tenant_id: str, actor_id: str,
                              job_id: str, backend_execution_id: str,
                              execution_spec_sha256: str, status: str,
                              output: Any, cleanup_confirmed: bool) -> None:
        tenant=_uuid(tenant_id,"tenant_id"); actor=_uuid(actor_id,"actor_id")
        job=_uuid(job_id,"job_id")
        if status not in {"running","succeeded","failed","timed_out","cleanup_pending","reconciliation_required"}:
            raise ExecutionControllerStoreError("unsupported backend state")
        if not isinstance(backend_execution_id,str) or not backend_execution_id or len(backend_execution_id)>256:
            raise ExecutionControllerStoreError("invalid backend_execution_id")
        if not isinstance(execution_spec_sha256,str) or not _SHA.fullmatch(execution_spec_sha256):
            raise ExecutionControllerStoreError("invalid execution_spec_sha256")
        encoded=_canonical(output) if output is not None else b"null"
        output_hash=hashlib.sha256(encoded).hexdigest() if output is not None else None
        if len(encoded)>1_048_576:
            raise ExecutionControllerStoreError("backend output exceeds 1 MiB")
        if not isinstance(cleanup_confirmed,bool):
            raise ExecutionControllerStoreError("cleanup_confirmed must be boolean")
        if status in {"succeeded","failed","timed_out"} and not cleanup_confirmed:
            raise ExecutionControllerStoreError("terminal result requires confirmed cleanup")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""UPDATE axis_sandbox_backend_executions
                    SET status=%s,output_json=%s::jsonb,output_sha256=%s,
                        cleanup_confirmed=%s,updated_at=now()
                    WHERE tenant_id=%s AND job_id=%s::uuid
                      AND backend_execution_id=%s
                      AND execution_spec_sha256=%s
                      AND status IN ('accepted','running','cleanup_pending','reconciliation_required')
                    RETURNING backend_record_id::text""",
                    (status,encoded.decode("utf-8"),output_hash,cleanup_confirmed,
                     tenant,job,backend_execution_id,execution_spec_sha256))
                row=cur.fetchone()
                if row is None:
                    cur.execute("""SELECT status,output_json,output_sha256,cleanup_confirmed
                        FROM axis_sandbox_backend_executions
                        WHERE tenant_id=%s AND job_id=%s::uuid
                          AND backend_execution_id=%s AND execution_spec_sha256=%s""",
                        (tenant,job,backend_execution_id,execution_spec_sha256))
                    old=cur.fetchone()
                    if old is None:
                        raise ExecutionControllerStoreError("backend execution identity does not match")
                    old_output=old[1] if isinstance(old[1],dict) else json.loads(old[1]) if isinstance(old[1],str) else old[1]
                    if (old[0],old_output,old[2].strip() if old[2] else None,old[3]) != (
                        status,output,output_hash,cleanup_confirmed):
                        raise ExecutionControllerStoreError("backend result is immutable once recorded")
                self.audit(conn,tenant,actor,{"event_type":"sandbox.backend.result_recorded",
                    "job_id":job,"backend_execution_id":backend_execution_id,
                    "status":status,"output_sha256":output_hash,
                    "cleanup_confirmed":cleanup_confirmed})
            finally: cur.close()


    def record_container_created(self, *, tenant_id: str, actor_id: str,
                                 job_id: str, backend_execution_id: str,
                                 container_id: str) -> None:
        tenant=_uuid(tenant_id,"tenant_id"); actor=_uuid(actor_id,"actor_id")
        job=_uuid(job_id,"job_id")
        if not isinstance(container_id,str) or not container_id or len(container_id)>256:
            raise ExecutionControllerStoreError("invalid container_id")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""UPDATE axis_sandbox_backend_executions
                    SET container_id=%s,status='running',updated_at=now()
                    WHERE tenant_id=%s AND job_id=%s::uuid
                      AND backend_execution_id=%s
                      AND status IN ('accepted','running')
                    RETURNING backend_record_id::text""",
                    (container_id,tenant,job,backend_execution_id))
                row=cur.fetchone()
                if row is None:
                    cur.execute("""SELECT container_id,status FROM axis_sandbox_backend_executions
                        WHERE tenant_id=%s AND job_id=%s::uuid
                          AND backend_execution_id=%s""",(tenant,job,backend_execution_id))
                    old=cur.fetchone()
                    if old is None or old[0]!=container_id or old[1] not in {"running","cleanup_pending","succeeded","failed","timed_out"}:
                        raise ExecutionControllerStoreError("container identity conflicts with durable backend record")
                self.audit(conn,tenant,actor,{"event_type":"sandbox.backend.container_created",
                    "job_id":job,"backend_execution_id":backend_execution_id,
                    "container_id":container_id})
            finally: cur.close()


    def claim_backend_work(self, *, tenant_id: str, limit: int = 1,
                           lease_seconds: int = 300) -> list[dict]:
        tenant=_uuid(tenant_id,"tenant_id")
        if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=20:
            raise ExecutionControllerStoreError("limit must be 1..20")
        if isinstance(lease_seconds,bool) or not isinstance(lease_seconds,int) or not 10<=lease_seconds<=3600:
            raise ExecutionControllerStoreError("lease_seconds must be 10..3600")
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""WITH candidates AS (
                    SELECT b.backend_record_id FROM axis_sandbox_backend_executions b
                    WHERE b.tenant_id=%s AND b.status='accepted'
                      AND (b.worker_lease_until IS NULL OR b.worker_lease_until<now())
                    ORDER BY b.created_at FOR UPDATE SKIP LOCKED LIMIT %s
                )
                UPDATE axis_sandbox_backend_executions b SET
                    worker_lease_until=now()+(%s * interval '1 second'),
                    worker_attempts=worker_attempts+1,updated_at=now()
                FROM candidates c WHERE b.backend_record_id=c.backend_record_id
                RETURNING b.job_id::text,b.backend_execution_id,
                    b.execution_spec_sha256,b.worker_attempts""",
                    (tenant,limit,lease_seconds))
                rows=cur.fetchall()
                result=[]
                for row in rows:
                    cur.execute("""SELECT actor_id::text,idempotency_key,skill_id,skill_version,
                        input_sha256,package_sha256 FROM axis_sandbox_jobs
                        WHERE tenant_id=%s AND job_id=%s::uuid""",(tenant,row[0]))
                    identity=cur.fetchone()
                    if identity is None:
                        raise ExecutionControllerStoreError("claimed backend job has no tenant-local job identity")
                    result.append({"job_id":row[0],"execution_id":row[1],
                        "execution_spec_sha256":row[2].strip(),"attempts":row[3],
                        "actor_id":identity[0],"idempotency_key":identity[1],
                        "skill_id":identity[2],"skill_version":identity[3],
                        "input_sha256":identity[4].strip(),"package_sha256":identity[5].strip()})
                return result
            finally: cur.close()

    def release_backend_lease(self, *, tenant_id: str, job_id: str,
                              backend_execution_id: str, error: str | None = None) -> None:
        tenant=_uuid(tenant_id,"tenant_id"); job=_uuid(job_id,"job_id")
        safe_error=(error[:256] if isinstance(error,str) else None)
        with self.tx(tenant) as conn:
            cur=conn.cursor()
            try:
                cur.execute("""UPDATE axis_sandbox_backend_executions
                    SET worker_lease_until=NULL,last_worker_error=%s,updated_at=now()
                    WHERE tenant_id=%s AND job_id=%s::uuid
                      AND backend_execution_id=%s AND status IN ('accepted','running','cleanup_pending')
                    RETURNING backend_record_id""",(safe_error,tenant,job,backend_execution_id))
                if cur.fetchone() is None:
                    raise ExecutionControllerStoreError("backend lease cannot be released for this state")
            finally: cur.close()


class PostgresDockerExecutionRecorder:
    """Bind Docker lifecycle callbacks to one immutable tenant/job execution."""
    def __init__(self, *, store: PostgresExecutionControllerStore,
                 tenant_id: str, actor_id: str, job_id: str,
                 backend_execution_id: str, execution_spec_sha256: str):
        self.store=store
        self.tenant_id=_uuid(tenant_id,"tenant_id")
        self.actor_id=_uuid(actor_id,"actor_id")
        self.job_id=_uuid(job_id,"job_id")
        self.backend_execution_id=backend_execution_id
        self.execution_spec_sha256=execution_spec_sha256

    def record_created(self, *, execution_id: str, labels: Mapping[str,str]) -> None:
        if (labels.get("io.axis.sandbox.tenant")!=self.tenant_id
                or labels.get("io.axis.sandbox.job")!=self.job_id
                or labels.get("io.axis.sandbox.idempotency") is None):
            raise ExecutionControllerStoreError("Docker labels do not match trusted tenant/job execution")
        self.store.record_container_created(tenant_id=self.tenant_id,
            actor_id=self.actor_id,job_id=self.job_id,
            backend_execution_id=self.backend_execution_id,container_id=execution_id)

    def record_result(self, *, status: str, output: Any,
                      cleanup_confirmed: bool) -> None:
        self.store.record_backend_result(tenant_id=self.tenant_id,
            actor_id=self.actor_id,job_id=self.job_id,
            backend_execution_id=self.backend_execution_id,
            execution_spec_sha256=self.execution_spec_sha256,
            status=status,output=output,cleanup_confirmed=cleanup_confirmed)
