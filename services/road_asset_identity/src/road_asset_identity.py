"""Tenant-scoped Road Asset Identity Engine.

Uses AXIS's existing authenticated principal and deny-by-default RBAC/ABAC.
The host injects a transaction factory that installs trusted PostgreSQL tenant
and actor context, plus an audit writer on the same connection.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from typing import Any, Callable, Mapping

from authorization import AuthorizationRequest, authorize

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_DOMAINS = {"road_automotive"}
_ASSET_TYPES = {"passenger_vehicle", "light_commercial_vehicle", "heavy_road_vehicle", "motorcycle", "trailer", "other_road_asset"}
_COMPONENT_STATES = {"installed", "removed", "replaced", "unknown"}


class RoadIdentityError(ValueError):
    """Invalid identity input or conflicting immutable record."""


def _id(value: Any, field: str) -> str:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise RoadIdentityError(f"invalid {field}")
    return value


def _json(value: Any, field: str) -> tuple[str, str]:
    try:
        body = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError):
        raise RoadIdentityError(f"{field} must be finite JSON data") from None
    if len(body.encode("utf-8")) > 65536:
        raise RoadIdentityError(f"{field} exceeds 64 KiB")
    return body, hashlib.sha256(body.encode("utf-8")).hexdigest()


def _principal_tenant(principal: Any) -> str:
    try:
        return str(uuid.UUID(principal.tenant_id))
    except (AttributeError, ValueError, TypeError):
        raise RoadIdentityError("principal must contain a UUID tenant_id") from None


class RoadAssetIdentityService:
    """Register assets/components and immutable configuration snapshots."""

    def __init__(self, *, transaction_for_tenant: Callable, audit_append: Callable):
        if not callable(transaction_for_tenant) or not callable(audit_append):
            raise TypeError("trusted transaction and same-transaction audit adapters required")
        self._transaction_for_tenant = transaction_for_tenant
        self._audit_append = audit_append

    @staticmethod
    def _authorise(principal: Any, *, now: int, permission: str, action: str) -> str:
        tenant = _principal_tenant(principal)
        authorize(
            principal,
            AuthorizationRequest(
                action=action,
                resource_tenant_id=tenant,
                required_permission=permission,
                data_classification="internal",
                environment=principal.context.environment,
            ),
            now=now,
        )
        return tenant

    def register_asset(self, *, principal: Any, now: int, asset_ref: str,
                       asset_type: str, manufacturer: str | None = None,
                       model: str | None = None, model_year: int | None = None,
                       identifiers: Mapping[str, Any] | None = None,
                       provenance: Mapping[str, Any] | None = None) -> dict[str, Any]:
        tenant = self._authorise(principal, now=now, permission="road.asset.register", action="road.asset.register")
        asset = _id(asset_ref, "asset_ref")
        if asset_type not in _ASSET_TYPES:
            raise RoadIdentityError("unsupported asset_type")
        if manufacturer is not None and (not isinstance(manufacturer, str) or len(manufacturer) > 160):
            raise RoadIdentityError("invalid manufacturer")
        if model is not None and (not isinstance(model, str) or len(model) > 160):
            raise RoadIdentityError("invalid model")
        if model_year is not None and (not isinstance(model_year, int) or isinstance(model_year, bool) or not 1886 <= model_year <= 2200):
            raise RoadIdentityError("invalid model_year")
        identifiers_json, identifiers_hash = _json(dict(identifiers or {}), "identifiers")
        provenance_json, provenance_hash = _json(dict(provenance or {}), "provenance")
        record = {
            "asset_type": asset_type, "manufacturer": manufacturer, "model": model,
            "model_year": model_year, "identifiers": json.loads(identifiers_json),
            "provenance": json.loads(provenance_json),
        }
        record_json, record_hash = _json(record, "asset_record")
        with self._transaction_for_tenant(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    """INSERT INTO axis_road_assets
                       (tenant_id, asset_ref, asset_type, identity_record, record_sha256, created_by)
                       VALUES (%s, %s, %s, %s::jsonb, %s, %s)
                       ON CONFLICT (tenant_id, asset_ref) DO NOTHING
                       RETURNING asset_ref, record_sha256, created_at""",
                    (tenant, asset, asset_type, record_json, record_hash, principal.account_id),
                )
                row = cur.fetchone()
                if row is None:
                    raise RoadIdentityError("asset_ref already exists; use the existing record or a new reference")
                self._audit_append(conn, tenant, principal.account_id, {
                    "event_type": "road.asset.registered", "asset_ref": asset,
                    "record_sha256": record_hash, "identifiers_sha256": identifiers_hash,
                    "provenance_sha256": provenance_hash,
                })
                return {"asset_ref": row[0], "record_sha256": row[1], "created_at": row[2],
                        "identity_state": "SUPPLIED_UNVERIFIED"}
            finally:
                cur.close()

    def get_asset(self, *, principal: Any, now: int, asset_ref: str) -> dict[str, Any] | None:
        tenant = self._authorise(principal, now=now, permission="road.asset.read", action="road.asset.read")
        asset = _id(asset_ref, "asset_ref")
        with self._transaction_for_tenant(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    """SELECT asset_ref, asset_type, identity_record, record_sha256, created_at
                       FROM axis_road_assets WHERE tenant_id=%s AND asset_ref=%s""",
                    (tenant, asset),
                )
                row = cur.fetchone()
                if row is None:
                    return None
                body = row[2] if isinstance(row[2], dict) else json.loads(row[2])
                return {"asset_ref": row[0], "asset_type": row[1], "identity_record": body,
                        "record_sha256": row[3], "created_at": row[4],
                        "identity_state": "SUPPLIED_UNVERIFIED"}
            finally:
                cur.close()

    def add_configuration_snapshot(self, *, principal: Any, now: int, asset_ref: str,
                                   configuration_ref: str, configuration: Mapping[str, Any],
                                   provenance: Mapping[str, Any]) -> dict[str, Any]:
        tenant = self._authorise(principal, now=now, permission="road.asset.configure", action="road.asset.configure")
        asset = _id(asset_ref, "asset_ref")
        config_ref = _id(configuration_ref, "configuration_ref")
        config_json, config_hash = _json(dict(configuration), "configuration")
        provenance_json, provenance_hash = _json(dict(provenance), "provenance")
        with self._transaction_for_tenant(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1 FROM axis_road_assets WHERE tenant_id=%s AND asset_ref=%s", (tenant, asset))
                if cur.fetchone() is None:
                    raise RoadIdentityError("asset does not exist in the active tenant")
                cur.execute(
                    """INSERT INTO axis_road_configurations
                       (tenant_id, asset_ref, configuration_ref, configuration, configuration_sha256, provenance, provenance_sha256, created_by)
                       VALUES (%s,%s,%s,%s::jsonb,%s,%s::jsonb,%s,%s)
                       ON CONFLICT (tenant_id, asset_ref, configuration_ref) DO NOTHING
                       RETURNING configuration_ref, configuration_sha256, created_at""",
                    (tenant, asset, config_ref, config_json, config_hash, provenance_json,
                     provenance_hash, principal.account_id),
                )
                row = cur.fetchone()
                if row is None:
                    raise RoadIdentityError("configuration_ref already exists; snapshots are immutable")
                self._audit_append(conn, tenant, principal.account_id, {
                    "event_type": "road.asset.configuration_recorded", "asset_ref": asset,
                    "configuration_ref": config_ref, "configuration_sha256": config_hash,
                    "provenance_sha256": provenance_hash,
                })
                return {"configuration_ref": row[0], "configuration_sha256": row[1],
                        "created_at": row[2], "verification_state": "NOT_VERIFIED"}
            finally:
                cur.close()

    def register_component(self, *, principal: Any, now: int, asset_ref: str,
                           component_ref: str, component_type: str,
                           manufacturer: str | None = None, serial_ref: str | None = None,
                           lifecycle_state: str = "installed",
                           provenance: Mapping[str, Any] | None = None) -> dict[str, Any]:
        tenant = self._authorise(principal, now=now, permission="road.component.register", action="road.component.register")
        asset = _id(asset_ref, "asset_ref")
        component = _id(component_ref, "component_ref")
        kind = _id(component_type, "component_type")
        if lifecycle_state not in _COMPONENT_STATES:
            raise RoadIdentityError("invalid lifecycle_state")
        if manufacturer is not None and (not isinstance(manufacturer, str) or len(manufacturer) > 160):
            raise RoadIdentityError("invalid manufacturer")
        if serial_ref is not None:
            serial_ref = _id(serial_ref, "serial_ref")
        provenance_json, provenance_hash = _json(dict(provenance or {}), "provenance")
        with self._transaction_for_tenant(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1 FROM axis_road_assets WHERE tenant_id=%s AND asset_ref=%s", (tenant, asset))
                if cur.fetchone() is None:
                    raise RoadIdentityError("asset does not exist in the active tenant")
                cur.execute(
                    """INSERT INTO axis_road_components
                       (tenant_id, asset_ref, component_ref, component_type, manufacturer, serial_ref, lifecycle_state, provenance, provenance_sha256, created_by)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s)
                       ON CONFLICT (tenant_id, component_ref) DO NOTHING
                       RETURNING component_ref, lifecycle_state, created_at""",
                    (tenant, asset, component, kind, manufacturer, serial_ref, lifecycle_state,
                     provenance_json, provenance_hash, principal.account_id),
                )
                row = cur.fetchone()
                if row is None:
                    raise RoadIdentityError("component_ref already exists; create a new versioned reference")
                self._audit_append(conn, tenant, principal.account_id, {
                    "event_type": "road.asset.component_registered", "asset_ref": asset,
                    "component_ref": component, "provenance_sha256": provenance_hash,
                })
                return {"component_ref": row[0], "lifecycle_state": row[1],
                        "created_at": row[2], "identity_state": "SUPPLIED_UNVERIFIED"}
            finally:
                cur.close()
