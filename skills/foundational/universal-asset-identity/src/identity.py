"""FND-002 deterministic, read-only mobility asset identity structuring.

No network, filesystem, database, cryptographic key or persistence access.
The host runtime must perform JSON Schema validation and authorisation.
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Tuple


SKILL_ID = "axis.foundational.universal-asset-identity"
SKILL_VERSION = "0.1.0"
LIMITATIONS = [
    "Identifier and issuer claims are not independently authenticated.",
    "No ownership, title, registration, authenticity or safety conclusion is made.",
    "No automatic asset merge, fuzzy matching, registry lookup or ID minting is performed.",
    "Domain-specific identifier syntax is not comprehensively validated.",
]


def structure_identities(payload: Mapping[str, Any]) -> Dict[str, Any]:
    """Structure caller-supplied asset identity claims without verifying them."""
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    request_id = payload.get("request_id")
    domain = payload.get("domain")
    asset_records = payload.get("asset_records")
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be a non-empty string")
    if not isinstance(domain, str) or not domain:
        raise ValueError("domain must be a non-empty string")
    if not isinstance(asset_records, list) or not asset_records:
        raise ValueError("asset_records must be a non-empty list")

    findings: List[Dict[str, Any]] = []
    identities: List[Dict[str, Any]] = []
    seen_claims: Dict[Tuple[str, str], List[Tuple[str, str]]] = {}

    def add(code: str, severity: str, message: str,
            asset_ids: List[str], refs: List[str]) -> None:
        findings.append({
            "code": code,
            "severity": severity,
            "message": message,
            "asset_ids": sorted(set(asset_ids)),
            "evidence_references": sorted(set(refs)),
            "kind": "observation",
        })

    for index, record in enumerate(asset_records):
        if not isinstance(record, Mapping):
            add("INVALID_ASSET_RECORD", "error",
                f"Asset record at index {index} is not an object.", [], [])
            continue

        asset_id = record.get("axis_asset_id")
        if not isinstance(asset_id, str) or not asset_id.strip():
            add("INVALID_AXIS_ASSET_ID", "error",
                f"Asset record at index {index} has no valid AXIS asset ID.", [], [])
            continue

        source = record.get("source")
        if not isinstance(source, Mapping):
            source = {}
        source_type = source.get("source_type")
        source_reference = source.get("source_reference")
        if not isinstance(source_type, str) or not source_type:
            source_type = "unknown"
            add("MISSING_ASSET_SOURCE_TYPE", "warning",
                "Asset source type is missing or invalid.", [asset_id], [])
        if not isinstance(source_reference, str) or not source_reference:
            source_reference = "unprovided"
            add("MISSING_ASSET_SOURCE_REFERENCE", "warning",
                "Asset source reference is missing.", [asset_id], [])

        identifiers_out: List[Dict[str, Any]] = []
        identifiers = record.get("identifiers")
        if not isinstance(identifiers, list):
            identifiers = []
            add("INVALID_IDENTIFIERS", "error",
                "Identifiers must be an array.", [asset_id], [source_reference])

        for claim_index, claim in enumerate(identifiers):
            if not isinstance(claim, Mapping):
                add("INVALID_IDENTIFIER_CLAIM", "warning",
                    f"Identifier claim at index {claim_index} is not an object.",
                    [asset_id], [source_reference])
                continue
            namespace = claim.get("namespace")
            value = claim.get("value")
            issuer = claim.get("issuer")
            evidence_ref = claim.get("evidence_reference")
            asserted_at = claim.get("asserted_at")
            declared_verification = claim.get("declared_verification")
            required = (namespace, value, issuer, evidence_ref, asserted_at, declared_verification)
            if not all(isinstance(item, str) and item.strip() for item in required):
                add("INCOMPLETE_IDENTIFIER_CLAIM", "warning",
                    "Identifier claim is missing one or more required string fields.",
                    [asset_id], [source_reference])
                continue

            # Comparison is namespace-scoped and trims surrounding whitespace only.
            # Original values are retained unchanged in the returned claim.
            comparison_key = (namespace, value.strip())
            seen_claims.setdefault(comparison_key, []).append((asset_id, evidence_ref))
            identifiers_out.append({
                "namespace": namespace,
                "value": value,
                "issuer": issuer,
                "evidence_reference": evidence_ref,
                "asserted_at": asserted_at,
                "declared_verification": declared_verification,
                "claim_status": "source_assertion",
            })

        identities.append({
            "axis_asset_id": asset_id,
            "asset_type": record.get("asset_type") if isinstance(record.get("asset_type"), str) else None,
            "manufacturer": record.get("manufacturer") if isinstance(record.get("manufacturer"), str) else None,
            "model": record.get("model") if isinstance(record.get("model"), str) else None,
            "identifiers": identifiers_out,
            "source": {
                "source_type": source_type,
                "source_reference": source_reference,
            },
        })

    for (namespace, normalized_value), claims in sorted(seen_claims.items()):
        asset_ids = sorted(set(asset_id for asset_id, _ in claims))
        evidence_refs = [ref for _, ref in claims]
        if len(claims) > 1:
            if len(asset_ids) > 1:
                add(
                    "IDENTIFIER_COLLISION",
                    "error",
                    f"Identifier value in namespace '{namespace}' is claimed by multiple AXIS asset IDs; no merge was performed.",
                    asset_ids,
                    evidence_refs,
                )
            else:
                add(
                    "DUPLICATE_IDENTIFIER_CLAIM",
                    "warning",
                    f"Repeated identifier claim detected within AXIS asset '{asset_ids[0]}'.",
                    asset_ids,
                    evidence_refs,
                )

    findings.sort(key=lambda item: (item["code"], item["asset_ids"], item["message"]))
    has_errors = any(item["severity"] == "error" for item in findings)
    has_warnings = any(item["severity"] == "warning" for item in findings)
    review_required = has_errors or has_warnings
    status = "partial" if has_errors else ("needs_review" if review_required else "completed")

    return {
        "request_id": request_id,
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "domain": domain,
        "status": status,
        "asset_count": len(identities),
        "identities": identities,
        "findings": findings,
        "human_review_required": review_required,
        "verification_status": "not_independently_verified",
        "limitations": list(LIMITATIONS),
    }
