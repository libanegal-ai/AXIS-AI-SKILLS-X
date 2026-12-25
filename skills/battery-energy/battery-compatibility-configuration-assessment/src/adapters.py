"""Offline, rights-gated adapter for OEM/customer compatibility evidence.

No network access is performed. The caller must supply a source document that
it is authorised to process for the stated purpose.
"""
from __future__ import annotations

PURPOSE = "battery_compatibility_assessment"


def requirements_from_document(document: dict, permission: dict) -> list[dict]:
    if not isinstance(document, dict) or not isinstance(permission, dict):
        raise ValueError("document and permission declarations must be objects")
    if permission.get("authorised") is not True:
        raise PermissionError("document processing authority is not confirmed")
    if PURPOSE not in permission.get("permitted_purposes", []):
        raise PermissionError("permission does not cover compatibility assessment")
    authority_ref = permission.get("authority_ref")
    if not isinstance(authority_ref, str) or not authority_ref.strip():
        raise PermissionError("documented authority reference is required")
    source_ref = document.get("source_ref")
    if not isinstance(source_ref, str) or not source_ref.strip():
        raise ValueError("source_ref is required")
    if not isinstance(document.get("source_revision"), str) or not document["source_revision"].strip():
        raise ValueError("source_revision is required")
    if not isinstance(document.get("requirements"), list) or not document["requirements"]:
        raise ValueError("at least one source requirement is required")

    output = []
    allowed = {"attribute", "operator", "expected_value", "unit"}
    for row in document["requirements"]:
        if not isinstance(row, dict) or set(row) != allowed:
            raise ValueError("each requirement must contain exactly attribute, operator, expected_value and unit")
        if not isinstance(row["attribute"], str) or not isinstance(row["unit"], str):
            raise ValueError("attribute and unit must be strings")
        if row["operator"] not in {"equals", "min", "max", "one_of"}:
            raise ValueError("unsupported requirement operator")
        output.append({
            **row,
            "source_ref": source_ref + "#" + document["source_revision"],
            "authority_ref": authority_ref,
        })
    return output
