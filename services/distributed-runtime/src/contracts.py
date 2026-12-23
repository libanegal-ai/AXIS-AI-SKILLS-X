"""Broker-neutral execution contracts. Host adapters must provide durable semantics."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Mapping, Protocol

@dataclass(frozen=True)
class ExecutionEnvelope:
    message_id: str
    tenant_id: str
    actor_id: str
    request_id: str
    correlation_id: str
    skill_id: str
    skill_version: str
    environment: str
    issued_at: int
    expires_at: int
    attempt: int
    idempotency_key: str
    payload: Mapping[str, Any]
    signature: str

@dataclass(frozen=True)
class ExecutionResult:
    status: str
    result: Mapping[str, Any] | None = None
    error_code: str | None = None
    retryable: bool = False

class DurableQueue(Protocol):
    def publish_with_outbox(self, envelope: ExecutionEnvelope, audit_event: Mapping[str, Any]) -> None: ...
    def receive(self, *, visibility_timeout_seconds: int) -> ExecutionEnvelope | None: ...
    def acknowledge(self, message_id: str) -> None: ...
    def retry(self, message_id: str, *, delay_seconds: int, reason_code: str) -> None: ...
    def dead_letter(self, message_id: str, *, reason_code: str) -> None: ...

class IdempotencyStore(Protocol):
    def begin(self, tenant_id: str, key: str, message_id: str) -> str: ...
    def complete(self, tenant_id: str, key: str, message_id: str, result: Mapping[str, Any]) -> None: ...
    def fail(self, tenant_id: str, key: str, message_id: str, reason_code: str) -> None: ...

class DurableAudit(Protocol):
    def append(self, *, tenant_id: str, actor_id: str, request_id: str,
               correlation_id: str, event_type: str, payload: Mapping[str, Any]) -> None: ...

class EnvelopeSigner(Protocol):
    def sign(self, canonical: bytes) -> str: ...
    def verify(self, canonical: bytes, signature: str) -> bool: ...
