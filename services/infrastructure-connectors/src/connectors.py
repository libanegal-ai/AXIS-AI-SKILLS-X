"""AXIS authorised-source ingestion contracts and read-only gateway.

No networking, database, credentials, source-system writes or actuation are
implemented here. Production hosts must inject trusted identity, source
authorisation, signature verification, persistence and audit adapters.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from typing import Callable, Mapping, Any

class ConnectorRejected(ValueError):
    pass

@dataclass(frozen=True)
class SourceGrant:
    tenant_ref: str
    source_ref: str
    connector_type: str
    allowed_asset_refs: frozenset[str]
    allowed_event_types: frozenset[str]
    active: bool = True
    read_only: bool = True

@dataclass(frozen=True)
class IngestionReceipt:
    tenant_ref: str
    source_ref: str
    event_id: str
    idempotency_key: str
    payload_sha256: str
    received_at: str
    status: str
    human_review_required: bool = True
    operational_action_issued: bool = False

class ReadOnlyConnectorGateway:
    """Validate authorised source events; delegate trust and storage to host."""
    def __init__(
        self,
        *,
        grant_resolver: Callable[[str, str], SourceGrant | None],
        signature_verifier: Callable[[Mapping[str, Any]], bool],
        persist_once: Callable[[str, str, str, dict], bool],
        clock: Callable[[], datetime] | None = None,
    ):
        self._grant_resolver = grant_resolver
        self._signature_verifier = signature_verifier
        self._persist_once = persist_once
        self._clock = clock or (lambda: datetime.now(timezone.utc))

    @staticmethod
    def _digest(payload: dict) -> str:
        try:
            canonical = json.dumps(payload, sort_keys=True, separators=(",",":"), ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ConnectorRejected("payload must be canonical JSON data") from exc
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def ingest(self, envelope: dict, *, authenticated_tenant_ref: str) -> IngestionReceipt:
        if not isinstance(envelope, dict):
            raise ConnectorRejected("event envelope must be an object")
        required = {"tenant_ref","source_ref","event_id","idempotency_key","event_type","asset_ref","observed_at","payload","signature"}
        if set(envelope) != required:
            raise ConnectorRejected("event envelope fields are missing or unsupported")
        if not authenticated_tenant_ref or envelope["tenant_ref"] != authenticated_tenant_ref:
            raise ConnectorRejected("authenticated tenant scope mismatch")
        for field in ("tenant_ref","source_ref","event_id","idempotency_key","event_type","asset_ref","signature"):
            if not isinstance(envelope[field], str) or not envelope[field].strip():
                raise ConnectorRejected(field + " must be a non-empty string")
        try:
            stamp = datetime.fromisoformat(envelope["observed_at"].replace("Z","+00:00"))
        except (TypeError, ValueError, AttributeError) as exc:
            raise ConnectorRejected("observed_at must be ISO-8601") from exc
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ConnectorRejected("observed_at must include timezone")
        if not isinstance(envelope["payload"], dict):
            raise ConnectorRejected("payload must be an object")
        grant = self._grant_resolver(envelope["tenant_ref"], envelope["source_ref"])
        if grant is None or not grant.active or not grant.read_only:
            raise ConnectorRejected("source grant missing, inactive or not read-only")
        if grant.tenant_ref != envelope["tenant_ref"] or grant.source_ref != envelope["source_ref"]:
            raise ConnectorRejected("source grant binding mismatch")
        if envelope["asset_ref"] not in grant.allowed_asset_refs:
            raise ConnectorRejected("asset is outside source grant")
        if envelope["event_type"] not in grant.allowed_event_types:
            raise ConnectorRejected("event type is outside source grant")
        if not self._signature_verifier(envelope):
            raise ConnectorRejected("source signature verification failed")
        payload_digest = self._digest(envelope["payload"])
        stored = self._persist_once(
            envelope["tenant_ref"], envelope["source_ref"], envelope["idempotency_key"],
            {"event_id":envelope["event_id"],"event_type":envelope["event_type"],"asset_ref":envelope["asset_ref"],"observed_at":envelope["observed_at"],"payload":envelope["payload"],"payload_sha256":payload_digest}
        )
        if stored is not True:
            raise ConnectorRejected("duplicate or conflicting idempotency key; manual reconciliation required")
        now = self._clock()
        if now.tzinfo is None or now.utcoffset() is None:
            raise ConnectorRejected("gateway clock must be timezone-aware")
        return IngestionReceipt(
            tenant_ref=envelope["tenant_ref"],source_ref=envelope["source_ref"],
            event_id=envelope["event_id"],idempotency_key=envelope["idempotency_key"],
            payload_sha256=payload_digest,received_at=now.astimezone(timezone.utc).isoformat(),
            status="ACCEPTED_FOR_REVIEW"
        )

def build_event_envelope(*, tenant_ref: str, source_ref: str, event_id: str,
                         idempotency_key: str, event_type: str, asset_ref: str,
                         observed_at: str, payload: dict, signature: str) -> dict:
    """Build a transport-neutral event shape; caller supplies signature."""
    return {"tenant_ref":tenant_ref,"source_ref":source_ref,"event_id":event_id,
            "idempotency_key":idempotency_key,"event_type":event_type,
            "asset_ref":asset_ref,"observed_at":observed_at,
            "payload":payload,"signature":signature}
