"""Configurable, read-only diagnostic triage for road-vehicle observations."""
from __future__ import annotations
import hashlib, json, re, uuid
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping
from authorization import AuthorizationRequest, authorize

ENGINE_VERSION = "0.1.0"
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_SEVERITIES = {"info", "warning", "review_required"}

class DiagnosticError(ValueError):
    pass

def _id(value, field):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise DiagnosticError("invalid " + field)
    return value

def _tenant(principal):
    try:
        return str(uuid.UUID(principal.tenant_id))
    except (AttributeError, TypeError, ValueError):
        raise DiagnosticError("authenticated principal requires UUID tenant_id") from None

def _number(value, field):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise DiagnosticError(field + " must be numeric")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise DiagnosticError(field + " must be numeric") from None
    if not result.is_finite():
        raise DiagnosticError(field + " must be finite")
    return result

def _digest(value):
    try:
        raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    except (TypeError, ValueError):
        raise DiagnosticError("input must be finite JSON-compatible data") from None
    return hashlib.sha256(raw).hexdigest()

class RoadVehicleDiagnosticEngine:
    """Evaluate supplied observations against explicit, caller-provided rules.

    No universal thresholds, proprietary protocol parsing, vehicle control or
    definitive fault/safety conclusions are implemented.
    """
    def assess(self, *, principal: Any, now: int, asset_ref: str,
               observations: list[Mapping[str, Any]],
               rule_pack: Mapping[str, Any]) -> dict[str, Any]:
        tenant = _tenant(principal)
        if getattr(principal.context, "tenant_id", None) != tenant or getattr(principal.context, "account_id", None) != str(principal.account_id):
            raise DiagnosticError("authenticated principal context does not match principal identity")
        authorize(principal, AuthorizationRequest(
            action="road.diagnostics.run", resource_tenant_id=tenant,
            required_permission="road.diagnostics.run",
            data_classification="internal",
            environment=principal.context.environment), now=now)
        asset = _id(asset_ref, "asset_ref")
        if not isinstance(observations, list) or not 1 <= len(observations) <= 5000:
            raise DiagnosticError("observations must contain 1..5000 entries")
        if not isinstance(rule_pack, Mapping) or set(rule_pack) != {"rule_pack_ref", "version", "rules"}:
            raise DiagnosticError("rule_pack must contain rule_pack_ref, version and rules")
        pack_ref = _id(rule_pack["rule_pack_ref"], "rule_pack_ref")
        version = _id(rule_pack["version"], "rule_pack version")
        rules = rule_pack["rules"]
        if not isinstance(rules, list) or len(rules) > 200:
            raise DiagnosticError("rules must be a list of at most 200 rules")
        validated = {}
        for index, rule in enumerate(rules):
            if not isinstance(rule, Mapping) or set(rule) != {"rule_ref", "field", "unit", "minimum", "maximum", "severity", "rationale"}:
                raise DiagnosticError("rule " + str(index) + " has invalid shape")
            ref = _id(rule["rule_ref"], "rule_ref")
            field = _id(rule["field"], "rule field")
            unit = rule["unit"]
            severity = rule["severity"]
            rationale = rule["rationale"]
            if not isinstance(unit, str) or not unit or len(unit) > 32:
                raise DiagnosticError("rule unit must be non-empty text")
            if severity not in _SEVERITIES:
                raise DiagnosticError("unsupported rule severity")
            if not isinstance(rationale, str) or not rationale.strip() or len(rationale) > 500:
                raise DiagnosticError("rule rationale is required (max 500)")
            low = None if rule["minimum"] is None else _number(rule["minimum"], "minimum")
            high = None if rule["maximum"] is None else _number(rule["maximum"], "maximum")
            if low is None and high is None:
                raise DiagnosticError("each rule requires a minimum or maximum")
            if low is not None and high is not None and low > high:
                raise DiagnosticError("rule minimum exceeds maximum")
            if ref in validated:
                raise DiagnosticError("duplicate rule_ref")
            validated[ref] = (field, unit, low, high, severity, rationale)
        findings = []
        matched = 0
        for index, observation in enumerate(observations):
            if not isinstance(observation, Mapping):
                raise DiagnosticError("observation must be an object")
            field = observation.get("field")
            unit = observation.get("canonical_unit")
            raw = observation.get("canonical_value")
            if raw is None:
                if observation.get("status") == "unsupported_unit":
                    findings.append({"code": "UNASSESSABLE_UNIT", "severity": "warning",
                                     "observation_index": index, "field": field})
                continue
            value = _number(raw, "canonical_value")
            for ref, (rule_field, rule_unit, low, high, severity, rationale) in validated.items():
                if field != rule_field:
                    continue
                if unit != rule_unit:
                    findings.append({"code": "RULE_UNIT_MISMATCH", "severity": "warning",
                                     "observation_index": index, "rule_ref": ref, "field": field})
                    continue
                outside = (low is not None and value < low) or (high is not None and value > high)
                if outside:
                    matched += 1
                    findings.append({"code": "CONFIGURED_RANGE_REVIEW", "severity": severity,
                                     "observation_index": index, "rule_ref": ref, "field": field,
                                     "unit": unit, "observed_value": str(value),
                                     "rationale": rationale})
        highest = "review_required" if any(x["severity"] == "review_required" for x in findings) else ("findings_present" if findings else "no_configured_rule_findings")
        result = {"engine_version": ENGINE_VERSION, "tenant_id": tenant, "asset_ref": asset,
                  "rule_pack_ref": pack_ref, "rule_pack_version": version,
                  "observations_evaluated": len(observations), "rules_evaluated": len(validated),
                  "configured_range_matches": matched, "status": highest, "findings": findings,
                  "input_sha256": _digest({"asset_ref": asset, "observations": observations, "rule_pack": rule_pack}),
                  "limitations": [
                      "Rules and thresholds are caller-supplied; their approval, suitability and legal authority are not independently verified.",
                      "No universal vehicle, battery, thermal or safety thresholds are applied.",
                      "A finding is a triage signal, not a confirmed fault, diagnosis, safety assessment or repair instruction.",
                      "No vehicle actuation, OEM control, BMS protection change or return-to-service decision is performed."
                  ]}
        return result
