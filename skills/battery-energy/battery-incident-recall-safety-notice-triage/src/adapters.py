"""Offline normaliser for supplied regulator/OEM recall exports.

This is deliberately a mapping adapter, not a live NHTSA/CPSC client. Feed
schemas and terms must be checked for each source before ingestion.
"""
from __future__ import annotations

PURPOSE = "battery_recall_notice_triage"
ALLOWED_JURISDICTIONS = {"US", "GB", "EU", "OTHER"}


def normalise_notice_rows(rows: list, source: dict, permission: dict) -> list[dict]:
    if not isinstance(rows, list) or not isinstance(source, dict) or not isinstance(permission, dict):
        raise ValueError("rows, source and permission must be supplied")
    if permission.get("authorised") is not True:
        raise PermissionError("source ingestion authority is not confirmed")
    if PURPOSE not in permission.get("permitted_purposes", []):
        raise PermissionError("permission does not cover recall notice triage")
    if not isinstance(permission.get("authority_ref"), str) or not permission["authority_ref"].strip():
        raise PermissionError("documented authority reference is required")
    for key in ("issuer_name", "source_ref", "jurisdiction", "retrieved_at"):
        if not isinstance(source.get(key), str) or not source[key].strip():
            raise ValueError(key + " is required")
    if source["jurisdiction"] not in ALLOWED_JURISDICTIONS:
        raise ValueError("unsupported jurisdiction label")
    if not isinstance(source.get("coverage_note"), str) or not source["coverage_note"].strip():
        raise ValueError("source coverage_note is required")
    output = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each source row must be an object")
        # Explicit allow-list: incident narratives and personal data are excluded.
        required = ("notice_ref", "notice_type", "published_at", "summary")
        if any(not isinstance(row.get(k), str) or not row[k].strip() for k in required):
            raise ValueError("source row missing required notice fields")
        ids = row.get("affected_identifiers", [])
        if not isinstance(ids, list) or any(not isinstance(v, str) or not v.strip() for v in ids):
            raise ValueError("affected_identifiers must be an array of non-empty strings")
        output.append({
            "notice_ref": row["notice_ref"],
            "notice_type": row["notice_type"],
            "issuer_name": source["issuer_name"],
            "source_ref": source["source_ref"],
            "published_at": row["published_at"],
            "effective_at": row.get("effective_at"),
            "summary": row["summary"],
            "affected_identifiers": ids,
            "evidence_refs": [source["source_ref"]],
            "jurisdiction": source["jurisdiction"],
            "retrieved_at": source["retrieved_at"],
            "coverage_note": source["coverage_note"],
            "authority_ref": permission["authority_ref"],
        })
    return output
