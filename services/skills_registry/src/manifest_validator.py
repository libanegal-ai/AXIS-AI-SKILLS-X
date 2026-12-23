"""Standard-library validator for the checked-in AXIS Skill manifest schema."""
from __future__ import annotations
import re
from datetime import datetime
from urllib.parse import urlsplit

class ManifestValidationError(ValueError):
    def __init__(self, errors):
        self.errors = tuple(errors)
        super().__init__("; ".join(self.errors))

def _type_ok(value, expected):
    if expected == "object": return isinstance(value, dict)
    if expected == "array": return isinstance(value, list)
    if expected == "string": return isinstance(value, str)
    if expected == "integer": return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number": return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean": return isinstance(value, bool)
    if expected == "null": return value is None
    return True

def _format_ok(value, fmt):
    if fmt == "uri":
        try:
            parsed = urlsplit(value)
            return bool(parsed.scheme and (parsed.netloc or parsed.scheme in {"urn", "mailto"}))
        except ValueError:
            return False
    if fmt == "date-time":
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return parsed.tzinfo is not None and parsed.utcoffset() is not None
        except (TypeError, ValueError):
            return False
    return True

def _validate(value, schema, path, errors):
    if not isinstance(schema, dict):
        errors.append(path + ": schema node must be an object")
        return
    expected = schema.get("type")
    if expected and not _type_ok(value, expected):
        errors.append(path + ": expected " + expected)
        return
    if "const" in schema and value != schema["const"]:
        errors.append(path + ": value does not match const")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(path + ": value is not in the allowed enum")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0): errors.append(path + ": string is too short")
        if len(value) > schema.get("maxLength", float("inf")): errors.append(path + ": string is too long")
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            errors.append(path + ": string does not match required pattern")
        if "format" in schema and not _format_ok(value, schema["format"]):
            errors.append(path + ": invalid " + schema["format"] + " format")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")): errors.append(path + ": number is below minimum")
        if value > schema.get("maximum", float("inf")): errors.append(path + ": number exceeds maximum")
    if isinstance(value, dict):
        required = schema.get("required", [])
        for key in required:
            if key not in value: errors.append(path + "." + key + ": required property missing")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in properties: errors.append(path + "." + str(key) + ": additional property not allowed")
        for key, child in properties.items():
            if key in value: _validate(value[key], child, path + "." + key, errors)
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0): errors.append(path + ": too few array items")
        if len(value) > schema.get("maxItems", float("inf")): errors.append(path + ": too many array items")
        if schema.get("uniqueItems") and len({repr(x) for x in value}) != len(value):
            errors.append(path + ": array items must be unique")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(value): _validate(item, item_schema, path + "[" + str(index) + "]", errors)

class SkillManifestValidator:
    """Validates against a supplied copy of the repository's canonical schema."""
    def __init__(self, schema):
        if not isinstance(schema, dict) or schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            raise TypeError("canonical Draft 2020-12 manifest schema is required")
        self.schema = schema

    def validate(self, manifest):
        errors = []
        _validate(manifest, self.schema, "$", errors)
        if isinstance(manifest, dict):
            execution = manifest.get("execution", {})
            permissions = manifest.get("permissions", {})
            if isinstance(execution, dict) and execution.get("networkAccess") is True:
                endpoints = permissions.get("externalServices", []) if isinstance(permissions, dict) else []
                if not endpoints:
                    errors.append("$.execution.networkAccess: network access requires declared externalServices")
            lifecycle = manifest.get("lifecycle", {})
            if isinstance(lifecycle, dict) and lifecycle.get("status") == "published":
                errors.append("$.lifecycle.status: publication is blocked until the separate release approval workflow is implemented")
        if errors: raise ManifestValidationError(errors)
        return {"valid": True, "manifest_version": manifest["manifestVersion"],
                "skill_id": manifest["skill"]["id"], "skill_version": manifest["skill"]["version"],
                "lifecycle_status": manifest["lifecycle"]["status"]}
