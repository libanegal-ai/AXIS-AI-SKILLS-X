"""Bounded, read-only telemetry quality assessment for AXIS.

This module assesses already-authorised event payloads. It does not connect to
sources, infer safe operating limits, raise operational alarms or actuate assets.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import json
from typing import Any

class TelemetryRejected(ValueError):
    pass

def assess_telemetry(
    *,
    tenant_ref: str,
    authenticated_tenant_ref: str,
    source_ref: str,
    asset_ref: str,
    observed_at: str,
    received_at: str,
    measurements: dict[str, Any],
    approved_fields: frozenset[str],
    max_age_seconds: int = 900,
    max_future_skew_seconds: int = 60,
    now: datetime | None = None,
) -> dict:
    """Return quality metadata, never a safety/operational judgement."""
    if not tenant_ref or tenant_ref != authenticated_tenant_ref:
        raise TelemetryRejected("authenticated tenant scope mismatch")
    for name, value in (("source_ref", source_ref), ("asset_ref", asset_ref)):
        if not isinstance(value, str) or not value.strip():
            raise TelemetryRejected(name + " is required")
    if not isinstance(measurements, dict) or not measurements:
        raise TelemetryRejected("measurements must be a non-empty object")
    if set(measurements) - set(approved_fields):
        raise TelemetryRejected("measurement field is not allowlisted")
    if isinstance(max_age_seconds, bool) or not isinstance(max_age_seconds, int) or max_age_seconds < 1:
        raise TelemetryRejected("max_age_seconds must be a positive integer")
    def parse(value: str, field: str) -> datetime:
        if not isinstance(value, str):
            raise TelemetryRejected(field + " must be ISO-8601")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise TelemetryRejected(field + " must be ISO-8601") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise TelemetryRejected(field + " must include timezone")
        return parsed.astimezone(timezone.utc)
    observed = parse(observed_at, "observed_at")
    received = parse(received_at, "received_at")
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise TelemetryRejected("assessment clock must include timezone")
    current = current.astimezone(timezone.utc)
    age = (current - observed).total_seconds()
    if age < -max_future_skew_seconds:
        raise TelemetryRejected("observation timestamp is too far in the future")
    if received < observed and (observed - received).total_seconds() > max_future_skew_seconds:
        raise TelemetryRejected("received_at predates observation beyond allowed clock skew")
    for key, value in measurements.items():
        if not isinstance(key, str) or not key.strip():
            raise TelemetryRejected("measurement names must be non-empty strings")
        if isinstance(value, bool) or not isinstance(value, (int, float, str)) or (isinstance(value, float) and (value != value or abs(value) == float("inf"))):
            raise TelemetryRejected("measurement values must be finite scalar values")
    canonical = json.dumps(measurements, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    stale = age > max_age_seconds
    return {
        "tenant_ref": tenant_ref,
        "source_ref": source_ref,
        "asset_ref": asset_ref,
        "observed_at": observed.isoformat(),
        "received_at": received.isoformat(),
        "age_seconds": max(0, int(age)),
        "freshness": "STALE" if stale else "CURRENT",
        "measurement_count": len(measurements),
        "measurement_fields": sorted(measurements),
        "payload_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "quality_flags": ["STALE_SOURCE_DATA"] if stale else [],
        "result_class": "INFORMATIONAL",
        "human_review_required": True,
        "operational_action_issued": False,
    }
