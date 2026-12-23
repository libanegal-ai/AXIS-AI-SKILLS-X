"""Trusted dispatcher for AXIS durable sandbox execution.

The backend adapter MUST implement durable create_or_get semantics keyed by
(tenant_id, job_id), persist a terminal result before container cleanup, and
serve get_result after the container no longer exists. This module orchestrates
that contract; it does not itself provide a Docker daemon or OS isolation.
"""
from __future__ import annotations
from typing import Any, Mapping

class TrustedDispatcherError(RuntimeError):
    pass

class TrustedExecutionDispatcher:
    def __init__(self, *, store: Any, backend: Any):
        for name in ("claim_dispatch","record_backend_acceptance",
                     "acknowledge_dispatch","record_backend_result"):
            if not callable(getattr(store,name,None)):
                raise TypeError("store."+name+" adapter required")
        for name in ("create_or_get","get_result"):
            if not callable(getattr(backend,name,None)):
                raise TypeError("backend."+name+" adapter required")
        self.store,self.backend=store,backend

    def dispatch_once(self, *, tenant_id: str, limit: int = 20,
                      lease_seconds: int = 60) -> dict:
        events=self.store.claim_dispatch(tenant_id=tenant_id,limit=limit,
                                         lease_seconds=lease_seconds)
        summary={"claimed":len(events),"accepted":0,"unresolved":0}
        for event in events:
            payload=event.get("payload")
            if not isinstance(payload,Mapping):
                summary["unresolved"]+=1
                continue
            required=("job_id","tenant_id","actor_id","skill_id","skill_version",
                      "input_sha256","package_sha256","execution_spec",
                      "execution_spec_sha256")
            if any(k not in payload for k in required) or payload["tenant_id"]!=tenant_id:
                summary["unresolved"]+=1
                continue
            try:
                # Backend operation must be idempotent on tenant_id + job_id.
                # A dispatcher crash after create_or_get is safe to replay:
                # the backend returns the same execution, never a second run.
                accepted=self.backend.create_or_get(
                    tenant_id=tenant_id,job_id=payload["job_id"],
                    actor_id=payload["actor_id"],skill_id=payload["skill_id"],
                    skill_version=payload["skill_version"],
                    input_sha256=payload["input_sha256"],
                    package_sha256=payload["package_sha256"],
                    execution_spec=payload["execution_spec"],
                    execution_spec_sha256=payload["execution_spec_sha256"])
                if not isinstance(accepted,Mapping):
                    raise TrustedDispatcherError("backend acceptance must be an object")
                execution_id=accepted.get("execution_id")
                if not isinstance(execution_id,str) or not execution_id:
                    raise TrustedDispatcherError("backend execution_id is required")
                self.store.record_backend_acceptance(
                    tenant_id=tenant_id,actor_id=payload["actor_id"],
                    job_id=payload["job_id"],backend_execution_id=execution_id,
                    execution_spec_sha256=payload["execution_spec_sha256"])
                self.store.acknowledge_dispatch(tenant_id=tenant_id,
                                                outbox_id=event["outbox_id"])
                summary["accepted"]+=1
            except Exception:
                # Leave the lease to expire. The next dispatcher calls the
                # same backend create_or_get key; it must return the same job.
                summary["unresolved"]+=1
        return summary

    def capture_result(self, *, tenant_id: str, actor_id: str,
                       job_id: str) -> dict:
        record=self.store.get_backend_execution(tenant_id=tenant_id,job_id=job_id)
        if record is None or not record.get("execution_id"):
            raise TrustedDispatcherError("backend execution has not been durably accepted")
        # get_result is an authoritative backend ledger read, not a container
        # lookup. It must work after the execution container has been removed.
        result=self.backend.get_result(tenant_id=tenant_id,job_id=job_id,
                                       execution_id=record["execution_id"])
        if not isinstance(result,Mapping):
            raise TrustedDispatcherError("backend result must be an object")
        status=result.get("status")
        if status not in {"running","succeeded","failed","timed_out",
                          "cleanup_pending","reconciliation_required"}:
            raise TrustedDispatcherError("backend returned an unsupported state")
        output=result.get("output")
        cleanup=result.get("cleanup_confirmed",False)
        self.store.record_backend_result(
            tenant_id=tenant_id,actor_id=actor_id,job_id=job_id,
            backend_execution_id=record["execution_id"],
            execution_spec_sha256=record["execution_spec_sha256"],
            status=status,output=output,cleanup_confirmed=cleanup)
        return {"job_id":job_id,"execution_id":record["execution_id"],
                "status":status,"cleanup_confirmed":cleanup}
