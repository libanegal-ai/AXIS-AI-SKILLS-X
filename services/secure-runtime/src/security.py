"""AXIS secure Skill invocation policy layer (Python standard library only).

This is an enforcement reference, not an OS/container sandbox. The host remains
responsible for authentication, isolation, durable storage and process controls.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict, Mapping, Optional, Sequence

ALLOWED_DOMAINS = {
    "road_electric_mobility", "aviation", "maritime", "railway",
    "heavy_equipment", "public_transport", "micromobility",
}
ALLOWED_DATA_CLASSES = {
    "public", "internal", "confidential", "personal", "sensitive", "safety_critical",
}
ALLOWED_LIFECYCLE = {"draft", "under_review", "approved_for_testing", "published", "deprecated", "revoked"}
MAX_PAYLOAD_BYTES = 1_000_000
MAX_JSON_DEPTH = 32
MAX_OUTPUT_BYTES = 1_000_000
ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")


class PolicyDenied(PermissionError):
    """Invocation rejected by a security policy."""


class ContractRejected(ValueError):
    """Input or output rejected by the host's JSON Schema validator."""


@dataclass(frozen=True)
class SkillDescriptor:
    skill_id: str
    version: str
    lifecycle_status: str
    commercial_use_allowed: bool
    required_scopes: tuple[str, ...]
    data_classes: tuple[str, ...]
    risk_classification: str
    human_approval_required: bool
    network_access: bool = False


@dataclass(frozen=True)
class ExecutionContext:
    tenant_id: str
    actor_id: str
    request_id: str
    correlation_id: str
    granted_scopes: tuple[str, ...]
    granted_data_classes: tuple[str, ...]
    environment: str


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def _depth(value: Any, level: int = 0) -> int:
    if level > MAX_JSON_DEPTH:
        raise ContractRejected("JSON nesting depth exceeds policy")
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ContractRejected("JSON object keys must be strings")
            _depth(item, level + 1)
    elif isinstance(value, list):
        for item in value:
            _depth(item, level + 1)
    elif isinstance(value, float):
        import math
        if not math.isfinite(value):
            raise ContractRejected("non-finite numeric values are not permitted")
    return level


def _safe_id(value: Any, field: str) -> str:
    if not isinstance(value, str) or not ID_PATTERN.fullmatch(value):
        raise PolicyDenied(f"{field} is missing or invalid")
    return value


class HashChainAudit:
    """In-memory hash-chain event recorder; not durable storage or a signature."""

    def __init__(self, hmac_key: Optional[bytes] = None) -> None:
        if hmac_key is not None and (not isinstance(hmac_key, bytes) or len(hmac_key) < 32):
            raise ValueError("HMAC key must contain at least 32 bytes")
        self._key = hmac_key
        self._events: list[Dict[str, Any]] = []
        self._head = "0" * 64

    def append(self, event: Mapping[str, Any]) -> Dict[str, Any]:
        body = dict(event)
        body["sequence"] = len(self._events) + 1
        body["previous_hash"] = self._head
        body["recorded_at_unix"] = int(time.time())
        digest = hashlib.sha256(_canonical(body)).hexdigest()
        record = {**body, "event_hash": digest}
        if self._key:
            record["event_hmac"] = hmac.new(self._key, digest.encode("ascii"), hashlib.sha256).hexdigest()
        self._events.append(record)
        self._head = digest
        return dict(record)

    def verify(self) -> bool:
        previous = "0" * 64
        for expected_sequence, record in enumerate(self._events, start=1):
            body = {k: v for k, v in record.items() if k not in {"event_hash", "event_hmac"}}
            if body.get("sequence") != expected_sequence or body.get("previous_hash") != previous:
                return False
            digest = hashlib.sha256(_canonical(body)).hexdigest()
            if not hmac.compare_digest(digest, str(record.get("event_hash", ""))):
                return False
            if self._key:
                expected = hmac.new(self._key, digest.encode("ascii"), hashlib.sha256).hexdigest()
                if not hmac.compare_digest(expected, str(record.get("event_hmac", ""))):
                    return False
            previous = digest
        return previous == self._head

    @property
    def events(self) -> tuple[Dict[str, Any], ...]:
        return tuple(dict(item) for item in self._events)


class SecureSkillRuntime:
    """Policy gate around host-injected Skill callables.

    schema_validator(schema, payload) must perform full JSON Schema validation
    and return exactly True on success. audit_sink(event) must durably persist
    events in production; this class cannot verify the sink's durability.
    """

    def __init__(
        self,
        *,
        environment: str,
        schema_validator: Callable[[Mapping[str, Any], Mapping[str, Any]], bool],
        audit_sink: Callable[[Mapping[str, Any]], Any],
        production_release_approved: bool = False,
        max_payload_bytes: int = MAX_PAYLOAD_BYTES,
        max_output_bytes: int = MAX_OUTPUT_BYTES,
    ) -> None:
        if environment not in {"test", "staging", "production"}:
            raise ValueError("environment must be test, staging or production")
        if not callable(schema_validator) or not callable(audit_sink):
            raise ValueError("schema_validator and audit_sink are mandatory")
        if not 1 <= max_payload_bytes <= MAX_PAYLOAD_BYTES or not 1 <= max_output_bytes <= MAX_OUTPUT_BYTES:
            raise ValueError("payload/output limits are outside the permitted range")
        self.environment = environment
        self.schema_validator = schema_validator
        self.audit_sink = audit_sink
        self.production_release_approved = production_release_approved
        self.max_payload_bytes = max_payload_bytes
        self.max_output_bytes = max_output_bytes

    def _audit(self, event: Mapping[str, Any]) -> None:
        result = self.audit_sink(dict(event))
        if self.environment == "production" and result is not True:
            raise PolicyDenied("durable audit sink did not confirm event persistence")

    def invoke(
        self,
        *,
        descriptor: SkillDescriptor,
        context: ExecutionContext,
        handler: Callable[[Mapping[str, Any], ExecutionContext], Mapping[str, Any]],
        payload: Mapping[str, Any],
        input_schema: Mapping[str, Any],
        output_schema: Mapping[str, Any],
    ) -> Dict[str, Any]:
        skill_id = _safe_id(descriptor.skill_id, "skill_id")
        tenant_id = _safe_id(context.tenant_id, "tenant_id")
        actor_id = _safe_id(context.actor_id, "actor_id")
        request_id = _safe_id(context.request_id, "request_id")
        correlation_id = _safe_id(context.correlation_id, "correlation_id")
        if context.environment != self.environment:
            raise PolicyDenied("execution environment mismatch")
        if descriptor.lifecycle_status not in ALLOWED_LIFECYCLE:
            raise PolicyDenied("unknown Skill lifecycle status")
        if descriptor.lifecycle_status in {"deprecated", "revoked"}:
            raise PolicyDenied("deprecated or revoked Skills cannot execute")
        if self.environment == "production":
            if not self.production_release_approved:
                raise PolicyDenied("production release approval is absent")
            if descriptor.lifecycle_status != "published":
                raise PolicyDenied("production requires a published Skill")
            if not descriptor.commercial_use_allowed:
                raise PolicyDenied("commercial-use rights are not approved")
        elif descriptor.lifecycle_status not in {"draft", "under_review", "approved_for_testing", "published"}:
            raise PolicyDenied("Skill lifecycle status is not executable in this environment")
        if descriptor.network_access:
            raise PolicyDenied("network-enabled Skills are denied by this runtime profile")
        if descriptor.risk_classification not in {"low", "moderate", "high", "critical"}:
            raise PolicyDenied("invalid risk classification")
        if not set(descriptor.required_scopes).issubset(set(context.granted_scopes)):
            raise PolicyDenied("required permission scopes are not granted")
        if not set(descriptor.data_classes).issubset(set(context.granted_data_classes)):
            raise PolicyDenied("required data classifications are not granted")
        if descriptor.human_approval_required:
            raise PolicyDenied("Skill requires a separate human approval workflow")
        if not callable(handler):
            raise PolicyDenied("Skill handler is unavailable")
        if not isinstance(payload, Mapping):
            raise ContractRejected("input payload must be a JSON object")
        _depth(payload)
        payload_bytes = _canonical(payload)
        if len(payload_bytes) > self.max_payload_bytes:
            raise ContractRejected("input payload exceeds byte limit")
        if self.schema_validator(input_schema, payload) is not True:
            raise ContractRejected("input JSON Schema validation failed")

        base_event = {
            "event_type": "skill_invocation_started",
            "tenant_id": tenant_id, "actor_id": actor_id,
            "request_id": request_id, "correlation_id": correlation_id,
            "skill_id": skill_id, "skill_version": descriptor.version,
            "environment": self.environment,
            "input_sha256": hashlib.sha256(payload_bytes).hexdigest(),
        }
        self._audit(base_event)
        try:
            result = handler(dict(payload), context)
            if not isinstance(result, Mapping):
                raise ContractRejected("Skill output must be a JSON object")
            _depth(result)
            output_bytes = _canonical(result)
            if len(output_bytes) > self.max_output_bytes:
                raise ContractRejected("output exceeds byte limit")
            if self.schema_validator(output_schema, result) is not True:
                raise ContractRejected("output JSON Schema validation failed")
            output = dict(result)
            self._audit({
                **base_event, "event_type": "skill_invocation_completed",
                "output_sha256": hashlib.sha256(output_bytes).hexdigest(),
                "outcome": "success",
            })
            return output
        except Exception as exc:
            self._audit({
                **base_event, "event_type": "skill_invocation_failed",
                "error_type": type(exc).__name__, "outcome": "failed",
            })
            raise
