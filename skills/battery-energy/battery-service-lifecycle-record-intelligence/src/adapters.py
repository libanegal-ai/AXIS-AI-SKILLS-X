"""Offline CSV adapter for customer-authorised service history exports."""
from __future__ import annotations
import csv
import io

PURPOSE = "battery_service_lifecycle_records"
REQUIRED_COLUMNS = {
    "event_ref", "event_type", "occurred_at", "recorded_at",
    "source_ref", "provider_ref", "description",
}
OPTIONAL_COLUMNS = {"component_ref", "warranty_ref", "evidence_refs"}


def events_from_csv(csv_text: str, permission: dict) -> list[dict]:
    if not isinstance(csv_text, str) or not csv_text.strip():
        raise ValueError("non-empty CSV text is required")
    if not isinstance(permission, dict) or permission.get("authorised") is not True:
        raise PermissionError("customer/data-owner authority is not confirmed")
    if PURPOSE not in permission.get("permitted_purposes", []):
        raise PermissionError("permission does not cover service lifecycle processing")
    authority_ref = permission.get("authority_ref")
    if not isinstance(authority_ref, str) or not authority_ref.strip():
        raise PermissionError("documented authority reference is required")

    reader = csv.DictReader(io.StringIO(csv_text))
    headers = set(reader.fieldnames or [])
    if not REQUIRED_COLUMNS.issubset(headers):
        raise ValueError("CSV is missing required service event columns")
    unexpected = headers - REQUIRED_COLUMNS - OPTIONAL_COLUMNS
    if unexpected:
        raise ValueError("CSV contains unsupported columns; remove personal or unrelated data: " + ", ".join(sorted(unexpected)))
    output = []
    for row in reader:
        if any(not isinstance(row.get(k), str) or not row[k].strip() for k in REQUIRED_COLUMNS):
            raise ValueError("service row contains an empty required field")
        event = {k: row[k].strip() for k in REQUIRED_COLUMNS}
        if row.get("component_ref", "").strip():
            event["component_ref"] = row["component_ref"].strip()
        if row.get("warranty_ref", "").strip():
            event["warranty_ref"] = row["warranty_ref"].strip()
        evidence = row.get("evidence_refs", "").strip()
        event["evidence_refs"] = [v.strip() for v in evidence.split(";") if v.strip()]
        event["authority_ref"] = authority_ref
        output.append(event)
    if not output:
        raise ValueError("CSV contains no service events")
    return output
