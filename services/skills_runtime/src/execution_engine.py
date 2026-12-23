"""Policy-gated AXIS Skill execution orchestrator.

The engine never executes Skill code in-process. It delegates package bytes to
an explicitly injected, independently operated sandbox adapter. No adapter,
no execution.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from typing import Any, Callable, Mapping

from authorization import AuthorizationRequest, authorize
from manifest_validator import SkillManifestValidator, ManifestValidationError
from package_verifier import SkillPackageVerifier, SkillPackageVerificationError

_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{2,127}$")
_VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$")
_IDEMPOTENCY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")


class SkillExecutionError(RuntimeError):
    """A Skill execution request was rejected or its trusted adapter failed."""


class SkillExecutionEngine:
    def __init__(self, *, registry_get: Callable, package_get: Callable,
                 manifest_validator: SkillManifestValidator,
                 package_verifier: SkillPackageVerifier,
                 sandbox_execute: Callable | None,
                 approval_check: Callable | None,
                 audit_append: Callable,
                 sandbox_broker: Any | None = None):
        for name, adapter in {
            "registry_get": registry_get,
            "package_get": package_get,
            "audit_append": audit_append,
        }.items():
            if not callable(adapter):
                raise TypeError(name + " trusted adapter is required")
        if not isinstance(manifest_validator, SkillManifestValidator):
            raise TypeError("canonical SkillManifestValidator required")
        if not isinstance(package_verifier, SkillPackageVerifier):
            raise TypeError("SkillPackageVerifier required")
        if sandbox_execute is not None and not callable(sandbox_execute):
            raise TypeError("sandbox_execute must be callable or None")
        if sandbox_broker is not None and not callable(getattr(sandbox_broker, "execute", None)):
            raise TypeError("sandbox_broker.execute adapter is required")
        if sandbox_execute is not None and sandbox_broker is not None:
            raise TypeError("provide sandbox_broker or sandbox_execute, not both")
        if approval_check is not None and not callable(approval_check):
            raise TypeError("approval_check must be callable or None")
        self.registry_get = registry_get
        self.package_get = package_get
        self.validator = manifest_validator
        self.verifier = package_verifier
        self.sandbox_broker = sandbox_broker
        self.sandbox_execute = sandbox_broker.execute if sandbox_broker is not None else sandbox_execute
        self.approval_check = approval_check
        self.audit = audit_append

    @staticmethod
    def _principal(principal: Any) -> tuple[str, str]:
        try:
            tenant = str(uuid.UUID(principal.tenant_id))
            actor = str(uuid.UUID(principal.account_id))
        except (AttributeError, TypeError, ValueError):
            raise SkillExecutionError("authenticated UUID tenant and actor are required") from None
        context = getattr(principal, "context", None)
        if getattr(context, "tenant_id", None) != tenant or getattr(context, "actor_id", None) != actor:
            raise SkillExecutionError("principal context does not match authenticated identity")
        return tenant, actor

    @staticmethod
    def _json_payload(value: Any) -> tuple[Any, str]:
        try:
            encoded = json.dumps(value, sort_keys=True, separators=(",", ":"),
                                 ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError):
            raise SkillExecutionError("input must be finite JSON-compatible data") from None
        if len(encoded.encode("utf-8")) > 1024 * 1024:
            raise SkillExecutionError("input payload exceeds 1 MiB")
        return json.loads(encoded), hashlib.sha256(encoded.encode("utf-8")).hexdigest()

    def execute(self, *, principal: Any, now: int, skill_id: str,
                skill_version: str, input_payload: Any, idempotency_key: str,
                approval_reference: str | None = None) -> dict[str, Any]:
        tenant, actor = self._principal(principal)
        if not isinstance(skill_id, str) or not _ID.fullmatch(skill_id):
            raise SkillExecutionError("invalid skill_id")
        if not isinstance(skill_version, str) or not _VERSION.fullmatch(skill_version):
            raise SkillExecutionError("invalid skill_version")
        if not isinstance(idempotency_key, str) or not _IDEMPOTENCY.fullmatch(idempotency_key):
            raise SkillExecutionError("idempotency_key must be 8-128 safe characters")
        payload, input_digest = self._json_payload(input_payload)

        authorize(principal, AuthorizationRequest(
            action="skills.execute", resource_tenant_id=tenant,
            required_permission="skills.execute", data_classification="internal",
            environment=principal.context.environment), now=now)

        # No production execution until a separately reviewed release gate exists.
        if principal.context.environment != "test":
            raise SkillExecutionError("Skill execution is restricted to the test environment")
        if self.sandbox_execute is None:
            raise SkillExecutionError("no approved external sandbox adapter is configured")

        try:
            record = self.registry_get(tenant, skill_id, skill_version)
        except Exception as exc:
            raise SkillExecutionError("trusted registry lookup failed") from exc
        if not isinstance(record, Mapping) or record.get("tenant_id") != tenant:
            raise SkillExecutionError("registry record missing or tenant mismatch")
        if record.get("skill_id") != skill_id or record.get("skill_version") != skill_version:
            raise SkillExecutionError("registry returned a different Skill version")
        if record.get("lifecycle_status") != "approved_for_testing":
            raise SkillExecutionError("only approved_for_testing Skill versions may execute in test")
        manifest = record.get("manifest")
        try:
            self.validator.validate(manifest)
        except (ManifestValidationError, TypeError, KeyError) as exc:
            raise SkillExecutionError("registered manifest failed validation") from exc

        skill = manifest["skill"]
        execution = manifest["execution"]
        permissions = manifest["permissions"]
        risk = manifest["risk"]
        if skill["id"] != skill_id or skill["version"] != skill_version:
            raise SkillExecutionError("manifest identity does not match requested version")
        if execution["mode"] != "request_response":
            raise SkillExecutionError("runtime v0.1 supports request_response mode only")
        if execution.get("networkAccess", False) and not permissions.get("externalServices"):
            raise SkillExecutionError("network access requires declared externalServices")
        declared_scopes = set(permissions.get("scopes", []))
        if not declared_scopes.issubset(set(principal.permissions)):
            raise SkillExecutionError("principal lacks one or more Skill-declared permission scopes")
        if permissions.get("tenantIsolationRequired", True) is not True:
            raise SkillExecutionError("tenant isolation cannot be disabled")

        needs_approval = bool(risk.get("humanApprovalRequired")) or risk.get("classification") in {"high", "critical"}
        if needs_approval:
            if self.approval_check is None or not isinstance(approval_reference, str) or not approval_reference:
                raise SkillExecutionError("explicit human approval is required")
            try:
                approved = self.approval_check(
                    principal=principal, tenant_id=tenant, actor_id=actor,
                    skill_id=skill_id, skill_version=skill_version,
                    approval_reference=approval_reference, input_sha256=input_digest, now=now)
            except Exception as exc:
                raise SkillExecutionError("approval service failed") from exc
            if approved is not True:
                raise SkillExecutionError("human approval is absent, invalid or expired")

        try:
            package_bytes = self.package_get(tenant, skill_id, skill_version)
            verified = self.verifier.verify(
                package_bytes,
                expected_package_sha256=record["package_sha256"],
                expected_manifest_sha256=record["manifest_sha256"])
        except (KeyError, SkillPackageVerificationError, Exception) as exc:
            raise SkillExecutionError("package retrieval or integrity verification failed") from exc
        if verified["manifest"] != manifest:
            raise SkillExecutionError("package manifest differs from trusted registry manifest")

        timeout = execution["timeoutSeconds"]
        memory = execution.get("memoryMb", 256)
        network_allowlist = list(permissions.get("externalServices", [])) if execution.get("networkAccess") else []
        request = {
            "tenant_id": tenant, "actor_id": actor,
            "skill_id": skill_id, "skill_version": skill_version,
            "package_bytes": package_bytes, "manifest": manifest,
            "input": payload, "timeout_seconds": timeout,
            "memory_mb": memory, "network_allowlist": network_allowlist,
            "idempotency_key": idempotency_key,
            "human_approval_reference": approval_reference if needs_approval else None,
        }
        try:
            result = self.sandbox_execute(**request)
        except Exception as exc:
            raise SkillExecutionError("external sandbox execution failed") from exc
        if not isinstance(result, Mapping) or result.get("status") not in {"succeeded", "failed", "timed_out"}:
            raise SkillExecutionError("sandbox returned an invalid execution envelope")
        # Output is treated as untrusted data; no side-effect or success claim is inferred.
        outcome = {
            "tenant_id": tenant, "actor_id": actor,
            "skill_id": skill_id, "skill_version": skill_version,
            "input_sha256": input_digest, "idempotency_key": idempotency_key,
            "sandbox_status": result["status"],
            "output": result.get("output") if result["status"] == "succeeded" else None,
            "sandbox_execution_id": result.get("execution_id"),
            "integrity_status": verified["integrity_status"],
            "human_approval_required": needs_approval,
            "execution_environment": "test",
        }
        self.audit({
            "event_type": "skills.execution.completed",
            "tenant_id": tenant, "actor_id": actor,
            "skill_id": skill_id, "skill_version": skill_version,
            "input_sha256": input_digest, "idempotency_key": idempotency_key,
            "sandbox_status": result["status"],
            "sandbox_execution_id": result.get("execution_id"),
            "package_sha256": verified["package_sha256"],
            "manifest_sha256": verified["manifest_sha256"],
            "approval_reference": approval_reference if needs_approval else None,
        })
        return outcome
