"""Vehicle configuration registry and append-only component lifecycle.

All writes reuse the existing AXIS principal, RBAC/ABAC authorizer, tenant
transaction adapter and same-transaction audit writer.
"""
from __future__ import annotations

import json
import re
import uuid
from typing import Any, Callable, Mapping

from authorization import AuthorizationRequest, authorize
from road_asset_identity import RoadIdentityError, _id, _json, _principal_tenant

_COMPONENT_EVENTS = {"installed", "removed", "replaced", "inspected", "transferred", "status_corrected"}
_POWERTRAINS = {"ice", "hybrid", "plug_in_hybrid", "battery_electric", "hydrogen_fuel_cell", "other", "unknown"}
_CONFIG_KEYS = {
    "powertrain", "fuel_type", "drive_type", "transmission", "body_type",
    "seating_capacity", "gross_vehicle_mass_kg", "battery_chemistry",
    "battery_capacity_kwh", "motor_count", "model_code", "market_region",
}


class VehicleConfigurationService:
    def __init__(self, *, transaction_for_tenant: Callable, audit_append: Callable):
        if not callable(transaction_for_tenant) or not callable(audit_append):
            raise TypeError("trusted tenant transaction and same-transaction audit adapters required")
        self.tx = transaction_for_tenant
        self.audit = audit_append

    @staticmethod
    def _authorise(principal: Any, now: int, permission: str, action: str) -> str:
        tenant = _principal_tenant(principal)
        authorize(principal, AuthorizationRequest(
            action=action, resource_tenant_id=tenant,
            required_permission=permission, data_classification="internal",
            environment=principal.context.environment,
        ), now=now)
        return tenant

    def record_configuration(self, *, principal: Any, now: int, asset_ref: str,
                             configuration_ref: str, configuration: Mapping[str, Any],
                             provenance: Mapping[str, Any]) -> dict[str, Any]:
        tenant = self._authorise(principal, now, "road.asset.configure", "road.asset.configure")
        asset = _id(asset_ref, "asset_ref")
        config_ref = _id(configuration_ref, "configuration_ref")
        if not isinstance(configuration, Mapping):
            raise RoadIdentityError("configuration must be an object")
        unknown = set(configuration) - _CONFIG_KEYS
        if unknown:
            raise RoadIdentityError("unsupported configuration fields: " + ", ".join(sorted(unknown)))
        body = dict(configuration)
        if "powertrain" in body and body["powertrain"] not in _POWERTRAINS:
            raise RoadIdentityError("unsupported powertrain value")
        for field in ("seating_capacity", "motor_count"):
            if field in body and (not isinstance(body[field], int) or isinstance(body[field], bool) or not 0 <= body[field] <= 1000):
                raise RoadIdentityError("invalid " + field)
        for field in ("gross_vehicle_mass_kg", "battery_capacity_kwh"):
            if field in body and (not isinstance(body[field], (int, float)) or isinstance(body[field], bool) or body[field] < 0):
                raise RoadIdentityError("invalid " + field)
        for field in ("battery_chemistry", "fuel_type", "drive_type", "transmission", "body_type", "model_code", "market_region"):
            if field in body and (not isinstance(body[field], str) or len(body[field]) > 120):
                raise RoadIdentityError("invalid " + field)
        config_json, config_hash = _json(body, "configuration")
        provenance_json, provenance_hash = _json(dict(provenance), "provenance")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1 FROM axis_road_assets WHERE tenant_id=%s AND asset_ref=%s", (tenant, asset))
                if cur.fetchone() is None:
                    raise RoadIdentityError("asset not found in tenant")
                cur.execute(
                    """INSERT INTO axis_road_configurations
                    (tenant_id,asset_ref,configuration_ref,configuration,configuration_sha256,provenance,provenance_sha256,created_by)
                    VALUES (%s,%s,%s,%s::jsonb,%s,%s::jsonb,%s,%s)
                    ON CONFLICT (tenant_id,asset_ref,configuration_ref) DO NOTHING
                    RETURNING configuration_ref,configuration_sha256,created_at""",
                    (tenant, asset, config_ref, config_json, config_hash, provenance_json, provenance_hash, principal.account_id),
                )
                row = cur.fetchone()
                if row is None:
                    raise RoadIdentityError("configuration_ref exists; snapshots are immutable")
                self.audit(conn, tenant, principal.account_id, {
                    "event_type": "road.vehicle.configuration_recorded", "asset_ref": asset,
                    "configuration_ref": config_ref, "configuration_sha256": config_hash,
                    "provenance_sha256": provenance_hash,
                })
                return {"configuration_ref": row[0], "configuration_sha256": row[1],
                        "created_at": row[2], "verification_state": "NOT_VERIFIED"}
            finally:
                cur.close()

    def record_component_event(self, *, principal: Any, now: int, asset_ref: str,
                               component_ref: str, event_ref: str, event_type: str,
                               occurred_at: str, details: Mapping[str, Any],
                               provenance: Mapping[str, Any]) -> dict[str, Any]:
        tenant = self._authorise(principal, now, "road.component.lifecycle", "road.component.lifecycle")
        asset = _id(asset_ref, "asset_ref")
        component = _id(component_ref, "component_ref")
        event = _id(event_ref, "event_ref")
        if event_type not in _COMPONENT_EVENTS:
            raise RoadIdentityError("unsupported component lifecycle event")
        if not isinstance(occurred_at, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", occurred_at):
            raise RoadIdentityError("occurred_at must be an ISO-8601 timestamp with timezone")
        details_json, details_hash = _json(dict(details), "details")
        provenance_json, provenance_hash = _json(dict(provenance), "provenance")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    """SELECT 1 FROM axis_road_components
                    WHERE tenant_id=%s AND asset_ref=%s AND component_ref=%s""",
                    (tenant, asset, component),
                )
                if cur.fetchone() is None:
                    raise RoadIdentityError("component not found on this asset in active tenant")
                cur.execute(
                    """INSERT INTO axis_road_component_events
                    (tenant_id,asset_ref,component_ref,event_ref,event_type,occurred_at,details,details_sha256,
                     provenance,provenance_sha256,created_by)
                    VALUES (%s,%s,%s,%s,%s,%s::timestamptz,%s::jsonb,%s,%s::jsonb,%s,%s)
                    ON CONFLICT (tenant_id,event_ref) DO NOTHING
                    RETURNING event_ref,event_type,occurred_at,created_at""",
                    (tenant, asset, component, event, event_type, occurred_at, details_json, details_hash,
                     provenance_json, provenance_hash, principal.account_id),
                )
                row = cur.fetchone()
                if row is None:
                    raise RoadIdentityError("event_ref already exists; lifecycle events are append-only")
                self.audit(conn, tenant, principal.account_id, {
                    "event_type": "road.component.lifecycle_recorded", "asset_ref": asset,
                    "component_ref": component, "event_ref": event,
                    "lifecycle_event": event_type, "details_sha256": details_hash,
                    "provenance_sha256": provenance_hash,
                })
                return {"event_ref": row[0], "event_type": row[1], "occurred_at": row[2],
                        "created_at": row[3], "verification_state": "NOT_VERIFIED"}
            finally:
                cur.close()

    def list_component_events(self, *, principal: Any, now: int,
                              asset_ref: str, component_ref: str) -> list[dict[str, Any]]:
        tenant = self._authorise(principal, now, "road.component.read", "road.component.read")
        asset = _id(asset_ref, "asset_ref")
        component = _id(component_ref, "component_ref")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    """SELECT event_ref,event_type,occurred_at,details,details_sha256,
                    provenance,provenance_sha256,created_at
                    FROM axis_road_component_events
                    WHERE tenant_id=%s AND asset_ref=%s AND component_ref=%s
                    ORDER BY occurred_at,event_ref""",
                    (tenant, asset, component),
                )
                rows = cur.fetchall()
                return [{"event_ref": r[0], "event_type": r[1], "occurred_at": r[2],
                         "details": r[3], "details_sha256": r[4], "provenance": r[5],
                         "provenance_sha256": r[6], "created_at": r[7]} for r in rows]
            finally:
                cur.close()
