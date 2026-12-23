"""AXIS Secure Sandbox Broker v0.1.0.
Delegates to an independently hardened container/VM backend; not an OS sandbox.
"""
from __future__ import annotations
import hashlib, json, re
from dataclasses import dataclass
from typing import Any, Callable, Mapping

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")
_TENANT = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
_MAX_INPUT = 1_048_576
_MAX_OUTPUT = 1_048_576

class SandboxRejected(RuntimeError):
    """Request or backend result failed the sandbox contract."""

def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                          allow_nan=False).encode("utf-8")
    except (TypeError, ValueError):
        raise SandboxRejected("payload must be finite JSON-compatible data") from None

@dataclass(frozen=True)
class SandboxSpec:
    tenant_id: str
    actor_id: str
    skill_id: str
    skill_version: str
    package_bytes: bytes
    package_sha256: str
    input_payload: Mapping[str, Any]
    input_sha256: str
    timeout_seconds: int
    memory_mb: int
    idempotency_key: str
    network_enabled: bool = False
    network_allowlist: tuple[str, ...] = ()
    filesystem_profile: str = "ephemeral_read_only_root"
    secret_injection: bool = False
    privileged: bool = False
    host_mounts: tuple[str, ...] = ()

class SecureSandboxBroker:
    """Fail-closed broker; backend must enforce actual OS/container isolation."""
    def __init__(self, *, backend: Any, job_store: Any, audit_append: Callable,
                 environment: str = "test", max_output_bytes: int = _MAX_OUTPUT) -> None:
        if environment != "test":
            raise ValueError("sandbox broker v0.1 is restricted to test")
        if not callable(getattr(backend, "run", None)):
            raise TypeError("backend.run adapter is required")
        for name in ("reserve", "get", "complete"):
            if not callable(getattr(job_store, name, None)):
                raise TypeError("job_store." + name + " adapter is required")
        if not callable(audit_append):
            raise TypeError("durable audit adapter is required")
        if not 1 <= max_output_bytes <= _MAX_OUTPUT:
            raise ValueError("max_output_bytes is outside policy")
        self.backend, self.jobs, self.audit = backend, job_store, audit_append
        self.environment, self.max_output_bytes = environment, max_output_bytes

    def _build_spec(self, request: Mapping[str, Any]) -> SandboxSpec:
        tenant, actor = request.get("tenant_id"), request.get("actor_id")
        if not isinstance(tenant, str) or not _TENANT.fullmatch(tenant):
            raise SandboxRejected("valid tenant UUID is required")
        if not isinstance(actor, str) or not _TENANT.fullmatch(actor):
            raise SandboxRejected("valid actor UUID is required")
        for field in ("skill_id", "skill_version"):
            value = request.get(field)
            if not isinstance(value, str) or not value or len(value) > 128:
                raise SandboxRejected("invalid " + field)
        key = request.get("idempotency_key")
        if not isinstance(key, str) or not _ID.fullmatch(key):
            raise SandboxRejected("invalid idempotency key")
        package = request.get("package_bytes")
        if not isinstance(package, bytes) or not package or len(package) > 50 * 1024 * 1024:
            raise SandboxRejected("package must be non-empty bytes under 50 MiB")
        payload = request.get("input")
        if not isinstance(payload, Mapping):
            raise SandboxRejected("input must be a JSON object")
        input_bytes = _canonical(payload)
        if len(input_bytes) > _MAX_INPUT:
            raise SandboxRejected("input exceeds 1 MiB")
        timeout, memory = request.get("timeout_seconds"), request.get("memory_mb")
        if isinstance(timeout, bool) or not isinstance(timeout, int) or not 1 <= timeout <= 300:
            raise SandboxRejected("timeout must be between 1 and 300 seconds")
        if isinstance(memory, bool) or not isinstance(memory, int) or not 32 <= memory <= 2048:
            raise SandboxRejected("memory_mb must be between 32 and 2048")
        allowlist = request.get("network_allowlist", [])
        if allowlist not in ([], (), None) or request.get("network_access") is True:
            raise SandboxRejected("network egress is disabled in sandbox broker v0.1")
        if not isinstance(request.get("manifest"), Mapping):
            raise SandboxRejected("validated manifest is required")
        return SandboxSpec(tenant, actor, request["skill_id"], request["skill_version"],
            package, hashlib.sha256(package).hexdigest(), dict(payload),
            hashlib.sha256(input_bytes).hexdigest(), timeout, memory, key)

    def execute(self, **request: Any) -> dict[str, Any]:
        spec = self._build_spec(request)
        job_key = (spec.tenant_id, spec.idempotency_key)
        prior = self.jobs.get(*job_key)
        if prior is not None:
            if prior.get("input_sha256") != spec.input_sha256 or prior.get("package_sha256") != spec.package_sha256:
                raise SandboxRejected("idempotency key is already bound to different content")
            if prior.get("status") in {"succeeded", "failed", "timed_out"}:
                return dict(prior["result"])
            raise SandboxRejected("an execution with this idempotency key is already in progress")
        reserved = self.jobs.reserve(tenant_id=spec.tenant_id, idempotency_key=spec.idempotency_key,
            input_sha256=spec.input_sha256, package_sha256=spec.package_sha256,
            skill_id=spec.skill_id, skill_version=spec.skill_version, actor_id=spec.actor_id)
        if reserved is not True:
            raise SandboxRejected("atomic idempotency reservation failed")
        event = {"event_type":"sandbox.execution.started","tenant_id":spec.tenant_id,
            "actor_id":spec.actor_id,"skill_id":spec.skill_id,"skill_version":spec.skill_version,
            "idempotency_key":spec.idempotency_key,"input_sha256":spec.input_sha256,
            "package_sha256":spec.package_sha256,"timeout_seconds":spec.timeout_seconds,
            "memory_mb":spec.memory_mb,"network_enabled":False}
        self.audit(event)
        backend_invoked = False
        try:
            backend_invoked = True
            raw = self.backend.run(spec)
            if not isinstance(raw, Mapping) or raw.get("status") not in {"succeeded","failed","timed_out"}:
                raise SandboxRejected("backend returned invalid result envelope")
            if raw.get("cleanup_confirmed") is not True:
                raise SandboxRejected("backend did not confirm process/container cleanup")
            if not isinstance(raw.get("execution_id"), str) or not raw["execution_id"]:
                raise SandboxRejected("backend execution_id is required")
            if raw.get("isolation_profile") != "container_or_vm":
                raise SandboxRejected("backend did not attest the required isolation profile")
            output = raw.get("output") if raw["status"] == "succeeded" else None
            output_bytes = _canonical(output) if output is not None else b"null"
            if len(output_bytes) > self.max_output_bytes:
                raise SandboxRejected("sandbox output exceeds configured limit")
            result = {"status":raw["status"],"execution_id":raw["execution_id"],
                "output":output,"cleanup_confirmed":True,"isolation_profile":"container_or_vm"}
            self.jobs.complete(*job_key, result=result, status=raw["status"])
            self.audit({**event,"event_type":"sandbox.execution.completed",
                "sandbox_status":raw["status"],"execution_id":raw["execution_id"],
                "output_sha256":hashlib.sha256(output_bytes).hexdigest()})
            return result
        except Exception as exc:
            # Once backend dispatch begins, its outcome may be uncertain. Keep
            # the durable job non-terminal for backend reconciliation; never
            # manufacture a failed terminal result from a timeout/cleanup error.
            if not backend_invoked:
                self.jobs.complete(*job_key,result={"status":"failed","output":None},status="failed")
            self.audit({**event,"event_type":
                "sandbox.execution.reconciliation_required" if backend_invoked
                else "sandbox.execution.failed","error_type":type(exc).__name__})
            if isinstance(exc, SandboxRejected):
                raise
            raise SandboxRejected("isolated backend execution failed; reconciliation may be required") from exc
