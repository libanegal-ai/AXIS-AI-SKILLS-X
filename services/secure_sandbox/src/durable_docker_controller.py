"""Durable trusted Docker backend controller.

The web/API process only records an idempotent backend execution. A dedicated
trusted worker calls run_once with a tenant-scoped spec resolver and Docker
backend factory. The resolver must return only authorised, digest-matching
package/input bytes for the claimed tenant/job.
"""
from __future__ import annotations
import hashlib
from typing import Any, Callable, Mapping
from execution_controller import PostgresDockerExecutionRecorder

class DurableDockerControllerError(RuntimeError):
    pass

class _SpecProxy:
    def __init__(self, base: Any, job_id: str):
        self._base=base
        self.job_id=job_id
    def __getattr__(self,name):
        return getattr(self._base,name)

class DurableDockerBackendController:
    def __init__(self, *, store: Any, spec_resolver: Callable,
                 backend_factory: Callable):
        for name in ("record_backend_acceptance","claim_backend_work",
                     "release_backend_lease"):
            if not callable(getattr(store,name,None)):
                raise TypeError("store."+name+" adapter required")
        if not callable(spec_resolver) or not callable(backend_factory):
            raise TypeError("authorised spec_resolver and backend_factory required")
        self.store,self.resolve,self.backend_factory=store,spec_resolver,backend_factory

    def create_or_get(self, *, tenant_id: str, job_id: str, actor_id: str,
                      skill_id: str, skill_version: str, input_sha256: str,
                      package_sha256: str, execution_spec: Mapping,
                      execution_spec_sha256: str) -> dict:
        # Deterministic backend identity makes retries converge on the same
        # ledger record even if the dispatcher crashes before acknowledging.
        execution_id="axis-"+hashlib.sha256(
            (tenant_id+":"+job_id).encode("utf-8")).hexdigest()
        self.store.record_backend_acceptance(tenant_id=tenant_id,
            actor_id=actor_id,job_id=job_id,
            backend_execution_id=execution_id,
            execution_spec_sha256=execution_spec_sha256)
        return {"execution_id":execution_id,"status":"accepted"}

    def get_result(self, *, tenant_id: str, job_id: str,
                   execution_id: str) -> dict:
        record=self.store.get_backend_execution(tenant_id=tenant_id,job_id=job_id)
        if record is None or record.get("execution_id")!=execution_id:
            raise DurableDockerControllerError("backend execution identity mismatch")
        return {"status":record["status"],"execution_id":execution_id,
                "output":record.get("output"),
                "cleanup_confirmed":record.get("cleanup_confirmed",False)}

    def run_once(self, *, tenant_id: str, limit: int = 1,
                 lease_seconds: int = 300) -> dict:
        jobs=self.store.claim_backend_work(tenant_id=tenant_id,limit=limit,
                                           lease_seconds=lease_seconds)
        summary={"claimed":len(jobs),"completed":0,"unresolved":0}
        for job in jobs:
            try:
                # The resolver must verify all immutable job/tenant/digest
                # bindings before returning executable bytes.
                spec=self.resolve(tenant_id=tenant_id,job_id=job["job_id"])
                if getattr(spec,"tenant_id",None)!=tenant_id:
                    raise DurableDockerControllerError("resolved spec tenant mismatch")
                if getattr(spec,"package_sha256",None) is None or getattr(spec,"input_sha256",None) is None:
                    raise DurableDockerControllerError("resolved spec is missing digests")
                if getattr(spec,"idempotency_key",None) is None:
                    raise DurableDockerControllerError("resolved spec is missing idempotency key")
                bound=_SpecProxy(spec,job["job_id"])
                recorder=PostgresDockerExecutionRecorder(store=self.store,
                    tenant_id=tenant_id,actor_id=getattr(spec,"actor_id"),
                    job_id=job["job_id"],backend_execution_id=job["execution_id"],
                    execution_spec_sha256=job["execution_spec_sha256"])
                backend=self.backend_factory(recorder)
                result=backend.run(bound)
                if result.get("cleanup_confirmed") and result.get("status") in {"succeeded","failed","timed_out"}:
                    summary["completed"]+=1
                else:
                    summary["unresolved"]+=1
                    self.store.release_backend_lease(tenant_id=tenant_id,
                        job_id=job["job_id"],backend_execution_id=job["execution_id"],
                        error="execution or cleanup remains unresolved")
            except Exception as exc:
                summary["unresolved"]+=1
                try:
                    self.store.release_backend_lease(tenant_id=tenant_id,
                        job_id=job["job_id"],backend_execution_id=job["execution_id"],
                        error=type(exc).__name__)
                except Exception:
                    pass
        return summary
