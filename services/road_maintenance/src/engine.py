"""Read-only trend-based maintenance review signals for road vehicles."""
from __future__ import annotations
import hashlib, json, re, uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping
from authorization import AuthorizationRequest, authorize

ENGINE_VERSION = "0.1.0"
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_DIRECTIONS = {"increasing", "decreasing", "either"}
_SEVERITIES = {"info", "warning", "review_required"}

class MaintenanceSignalError(ValueError): pass

def _tenant(principal):
    try:
        tenant, account = str(uuid.UUID(principal.tenant_id)), str(uuid.UUID(principal.account_id))
    except (AttributeError, TypeError, ValueError):
        raise MaintenanceSignalError("authenticated principal requires UUID tenant_id and account_id") from None
    if getattr(principal.context, "tenant_id", None) != tenant or getattr(principal.context, "account_id", None) != account:
        raise MaintenanceSignalError("authenticated principal context does not match principal identity")
    return tenant

def _id(value, field):
    if not isinstance(value, str) or not _ID.fullmatch(value): raise MaintenanceSignalError("invalid " + field)
    return value

def _decimal(value, field):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)): raise MaintenanceSignalError(field + " must be numeric")
    try: result = Decimal(str(value))
    except (InvalidOperation, ValueError): raise MaintenanceSignalError(field + " must be numeric") from None
    if not result.is_finite(): raise MaintenanceSignalError(field + " must be finite")
    return result

def _timestamp(value):
    if not isinstance(value, str) or len(value) > 64: raise MaintenanceSignalError("observed_at_utc must be ISO-8601 text")
    try: parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError: raise MaintenanceSignalError("observed_at_utc must be ISO-8601") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None: raise MaintenanceSignalError("observed_at_utc must include a timezone")
    return parsed.astimezone(timezone.utc)

def _digest(value):
    try: raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    except (TypeError, ValueError): raise MaintenanceSignalError("input must be finite JSON-compatible data") from None
    return hashlib.sha256(raw).hexdigest()

class RoadVehiclePredictiveMaintenanceEngine:
    """Compute configured trend signals; never claim calibrated failure prediction."""
    def assess(self, *, principal: Any, now: int, asset_ref: str,
               observations: list[Mapping[str, Any]], policy_pack: Mapping[str, Any]) -> dict[str, Any]:
        tenant = _tenant(principal)
        authorize(principal, AuthorizationRequest(action="road.maintenance.predict",
            resource_tenant_id=tenant, required_permission="road.maintenance.predict",
            data_classification="internal", environment=principal.context.environment), now=now)
        asset = _id(asset_ref, "asset_ref")
        if not isinstance(observations, list) or not 1 <= len(observations) <= 10000:
            raise MaintenanceSignalError("observations must contain 1..10000 entries")
        if not isinstance(policy_pack, Mapping) or set(policy_pack) != {"policy_pack_ref", "version", "policies"}:
            raise MaintenanceSignalError("policy_pack must contain policy_pack_ref, version and policies")
        pack_ref, version = _id(policy_pack["policy_pack_ref"], "policy_pack_ref"), _id(policy_pack["version"], "policy_pack version")
        policies = policy_pack["policies"]
        if not isinstance(policies, list) or len(policies) > 200: raise MaintenanceSignalError("policies must be a list of at most 200 policies")
        validated = {}
        required = {"policy_ref", "field", "unit", "minimum_samples", "minimum_span_seconds",
                    "maximum_gap_seconds", "direction", "maximum_rate_per_day", "severity", "rationale"}
        for index, p in enumerate(policies):
            if not isinstance(p, Mapping) or set(p) != required: raise MaintenanceSignalError("policy " + str(index) + " has invalid shape")
            ref, field = _id(p["policy_ref"], "policy_ref"), _id(p["field"], "policy field")
            if not isinstance(p["unit"], str) or not p["unit"] or len(p["unit"]) > 32: raise MaintenanceSignalError("policy unit must be non-empty text")
            for value, name, low, high in ((p["minimum_samples"], "minimum_samples", 3, 10000),
                (p["minimum_span_seconds"], "minimum_span_seconds", 1, 31536000),
                (p["maximum_gap_seconds"], "maximum_gap_seconds", 1, 31536000)):
                if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
                    raise MaintenanceSignalError(name + " is outside permitted bounds")
            if p["direction"] not in _DIRECTIONS: raise MaintenanceSignalError("unsupported trend direction")
            rate = _decimal(p["maximum_rate_per_day"], "maximum_rate_per_day")
            if rate <= 0: raise MaintenanceSignalError("maximum_rate_per_day must be positive")
            if p["severity"] not in _SEVERITIES: raise MaintenanceSignalError("unsupported severity")
            if not isinstance(p["rationale"], str) or not p["rationale"].strip() or len(p["rationale"]) > 500:
                raise MaintenanceSignalError("policy rationale is required (max 500)")
            if ref in validated: raise MaintenanceSignalError("duplicate policy_ref")
            validated[ref] = p
        parsed = []
        for item in observations:
            if not isinstance(item, Mapping): raise MaintenanceSignalError("observation must be an object")
            if item.get("status") not in (None, "normalised") or item.get("canonical_value") is None: continue
            if item.get("field") is None: continue
            parsed.append((item["field"], item.get("canonical_unit"), _decimal(item["canonical_value"], "canonical_value"),
                           _timestamp(item.get("observed_at_utc"))))
        signals, coverage = [], []
        for ref, p in validated.items():
            pts = sorted((t, v) for f, u, v, t in parsed if f == p["field"] and u == p["unit"])
            if len(pts) < p["minimum_samples"]:
                coverage.append({"policy_ref": ref, "status": "insufficient_samples", "available_samples": len(pts), "required_samples": p["minimum_samples"]}); continue
            span = (pts[-1][0] - pts[0][0]).total_seconds()
            gaps = [(pts[i][0] - pts[i-1][0]).total_seconds() for i in range(1, len(pts))]
            if span < p["minimum_span_seconds"] or max(gaps, default=0) > p["maximum_gap_seconds"]:
                coverage.append({"policy_ref": ref, "status": "insufficient_temporal_coverage",
                    "span_seconds": int(span), "maximum_gap_seconds": int(max(gaps, default=0))}); continue
            origin = pts[0][0]
            xs = [Decimal(str((t-origin).total_seconds()/86400.0)) for t, _ in pts]
            ys = [v for _, v in pts]
            mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
            den = sum((x-mx)**2 for x in xs)
            if den == 0:
                coverage.append({"policy_ref": ref, "status": "no_time_variation"}); continue
            slope = sum((x-mx)*(y-my) for x,y in zip(xs,ys))/den
            rising, falling = slope > 0, slope < 0
            match = p["direction"] == "either" or (p["direction"] == "increasing" and rising) or (p["direction"] == "decreasing" and falling)
            coverage.append({"policy_ref": ref, "status": "assessed", "sample_count": len(pts),
                             "span_seconds": int(span), "maximum_gap_seconds": int(max(gaps, default=0))})
            if match and abs(slope) > _decimal(p["maximum_rate_per_day"], "maximum_rate_per_day"):
                signals.append({"code": "CONFIGURED_TREND_REVIEW", "policy_ref": ref, "field": p["field"],
                    "unit": p["unit"], "estimated_rate_per_day": str(slope),
                    "configured_maximum_rate_per_day": str(p["maximum_rate_per_day"]),
                    "direction": "increasing" if rising else "decreasing", "severity": p["severity"],
                    "rationale": p["rationale"]})
        status = "review_required" if any(s["severity"] == "review_required" for s in signals) else ("signals_present" if signals else "no_configured_trend_signal")
        return {"engine_version": ENGINE_VERSION, "tenant_id": tenant, "asset_ref": asset,
            "policy_pack_ref": pack_ref, "policy_pack_version": version, "observations_received": len(observations),
            "policies_evaluated": len(validated), "status": status, "maintenance_review_signals": signals,
            "policy_coverage": coverage,
            "input_sha256": _digest({"asset_ref": asset, "observations": observations, "policy_pack": policy_pack}),
            "limitations": [
                "Outputs are configured trend-review signals, not failure probabilities or remaining-useful-life estimates.",
                "Policy thresholds, approval, asset applicability and maintenance authority are caller-supplied and not independently verified.",
                "Insufficient data coverage is reported; missing data is not treated as a healthy condition.",
                "No universal thresholds, confirmed diagnosis, repair instruction, safety assessment or return-to-service decision is produced.",
                "No vehicle actuation, OEM control, BMS protection change, network access or third-party data retrieval is performed."]}
