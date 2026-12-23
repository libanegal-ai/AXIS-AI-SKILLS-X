"""AXIS sandbox execution reconciliation worker v0.1.0.

Queries an authoritative backend record. It never resubmits a Skill execution.
"""
from __future__ import annotations
import hashlib, json
from typing import Any, Callable, Mapping

_TERMINAL = {"succeeded", "failed", "timed_out"}
_LOOKUP = {"running", "cleanup_pending", "succeeded", "failed", "timed_out", "not_found", "unknown"}

class ReconciliationError(RuntimeError):
    pass

def _bounded_result(record: Mapping[str, Any], max_output_bytes: int) -> dict[str, Any]:
    status=record.get("status")
    if status not in _TERMINAL:
        raise ReconciliationError("backend record is not terminal")
    execution_id=record.get("execution_id")
    if not isinstance(execution_id,str) or not execution_id:
        raise ReconciliationError("authoritative execution_id is required")
    if record.get("cleanup_confirmed") is not True:
        raise ReconciliationError("backend cleanup is not confirmed")
    if record.get("isolation_profile") != "container_or_vm":
        raise ReconciliationError("required isolation profile is not confirmed")
    output=record.get("output") if status=="succeeded" else None
    try:
        encoded=json.dumps(output,sort_keys=True,separators=(",",":"),
            ensure_ascii=False,allow_nan=False).encode("utf-8")
    except (TypeError,ValueError):
        raise ReconciliationError("backend output is not finite JSON") from None
    if len(encoded)>max_output_bytes:
        raise ReconciliationError("backend output exceeds configured limit")
    return {"status":status,"execution_id":execution_id,"output":output,
        "cleanup_confirmed":True,"isolation_profile":"container_or_vm",
        "output_sha256":hashlib.sha256(encoded).hexdigest()}

class SandboxExecutionReconciler:
    """Resolve stale jobs using backend.lookup; unresolved jobs remain leased.

    backend.lookup(tenant_id=..., idempotency_key=..., execution_id=...)
    must query an authoritative backend control plane, not start execution.
    """
    def __init__(self, *, job_store: Any, backend: Any,
                 audit_append: Callable, max_output_bytes: int = 1_048_576):
        for name in ("claim_stale","complete"):
            if not callable(getattr(job_store,name,None)):
                raise TypeError("job_store."+name+" adapter required")
        if not callable(getattr(backend,"lookup",None)):
            raise TypeError("backend.lookup adapter required")
        if not callable(audit_append):
            raise TypeError("durable audit adapter required")
        if isinstance(max_output_bytes,bool) or not isinstance(max_output_bytes,int) or not 1<=max_output_bytes<=1_048_576:
            raise ValueError("max_output_bytes must be 1..1048576")
        self.jobs,self.backend,self.audit=job_store,backend,audit_append
        self.max_output_bytes=max_output_bytes

    def reconcile(self, *, tenant_id: str, stale_seconds: int = 120,
                  lease_seconds: int = 60, limit: int = 50) -> dict[str, Any]:
        claimed=self.jobs.claim_stale(tenant_id=tenant_id,stale_seconds=stale_seconds,
            lease_seconds=lease_seconds,limit=limit)
        summary={"claimed":len(claimed),"completed":0,"unresolved":0,"rejected":0}
        for job in claimed:
            key=job.get("idempotency_key")
            try:
                record=self.backend.lookup(tenant_id=tenant_id,
                    idempotency_key=key,execution_id=job.get("execution_id"))
                if not isinstance(record,Mapping) or record.get("status") not in _LOOKUP:
                    raise ReconciliationError("backend lookup returned an invalid status")
                status=record["status"]
                if status in {"running","cleanup_pending","not_found","unknown"}:
                    summary["unresolved"]+=1
                    self.audit({"event_type":"sandbox.reconciliation.pending",
                        "tenant_id":tenant_id,"job_id":job.get("job_id"),
                        "idempotency_key":key,"backend_status":status})
                    continue
                if job.get("execution_id") and record.get("execution_id") != job["execution_id"]:
                    raise ReconciliationError("backend execution ID does not match the job")
                result=_bounded_result(record,self.max_output_bytes)
                self.jobs.complete(tenant_id,key,result=result,status=result["status"])
                self.audit({"event_type":"sandbox.reconciliation.completed",
                    "tenant_id":tenant_id,"job_id":job.get("job_id"),
                    "idempotency_key":key,"status":result["status"],
                    "execution_id":result["execution_id"],
                    "output_sha256":result["output_sha256"]})
                summary["completed"]+=1
            except ReconciliationError as exc:
                summary["rejected"]+=1
                self.audit({"event_type":"sandbox.reconciliation.rejected",
                    "tenant_id":tenant_id,"job_id":job.get("job_id"),
                    "idempotency_key":key,"reason":str(exc)})
            except Exception as exc:
                # Fail closed. The lease expires and a later pass may inspect again.
                summary["unresolved"]+=1
                self.audit({"event_type":"sandbox.reconciliation.error",
                    "tenant_id":tenant_id,"job_id":job.get("job_id"),
                    "idempotency_key":key,"error_type":type(exc).__name__})
        return summary
