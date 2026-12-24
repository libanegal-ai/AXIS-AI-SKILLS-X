"""AXIS Maintenance History Record Linking.

First-party, deterministic structuring of caller-supplied maintenance records.
Links only by exact caller-supplied asset reference; no identity resolution.
"""
import datetime

SKILL_ID = "axis.road.maintenance-history-record-linking"
SKILL_VERSION = "0.1.0"
MAX_RECORDS = 500


def _str(value, field, limit=500):
    if not isinstance(value, str):
        raise ValueError(f"{field}_must_be_string")
    value = value.strip()
    if not value or len(value) > limit:
        raise ValueError(f"{field}_invalid")
    return value


def _date(value):
    value = _str(value, "service_date", 10)
    try:
        parsed = datetime.date.fromisoformat(value)
    except ValueError:
        raise ValueError("service_date_invalid") from None
    if parsed.isoformat() != value:
        raise ValueError("service_date_invalid")
    return value


def run(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload_must_be_object")
    if set(payload) != {"request_id", "target_asset_ref", "records"}:
        raise ValueError("payload_fields_mismatch")

    request_id = _str(payload["request_id"], "request_id", 120)
    target = _str(payload["target_asset_ref"], "target_asset_ref", 200)
    records = payload["records"]
    if not isinstance(records, list) or len(records) > MAX_RECORDS:
        raise ValueError("records_invalid")

    seen = set()
    linked = []
    excluded = []
    for index, item in enumerate(records):
        required = {"record_ref", "asset_ref", "service_date", "event_type", "summary", "source_ref", "odometer_value", "odometer_unit"}
        if not isinstance(item, dict) or set(item) != required:
            raise ValueError(f"record_{index}_fields_mismatch")
        record_ref = _str(item["record_ref"], "record_ref", 200)
        if record_ref in seen:
            raise ValueError("record_ref_duplicate")
        seen.add(record_ref)
        asset_ref = _str(item["asset_ref"], "asset_ref", 200)
        service_date = _date(item["service_date"])
        event_type = _str(item["event_type"], "event_type", 60)
        summary = _str(item["summary"], "summary", 2000)
        source_ref = _str(item["source_ref"], "source_ref", 500)

        odometer = item["odometer_value"]
        unit = item["odometer_unit"]
        if odometer is None:
            if unit is not None:
                raise ValueError("odometer_unit_requires_value")
        else:
            if isinstance(odometer, bool) or not isinstance(odometer, (int, float)):
                raise ValueError("odometer_value_invalid")
            if odometer < 0 or odometer > 100000000:
                raise ValueError("odometer_value_invalid")
            if unit not in {"km", "mi", "hours"}:
                raise ValueError("odometer_unit_invalid")
        if asset_ref == target:
            linked.append({
                "record_ref": record_ref,
                "asset_ref": asset_ref,
                "service_date": service_date,
                "event_type": event_type,
                "summary": summary,
                "source_ref": source_ref,
                "odometer_value": odometer,
                "odometer_unit": unit
            })
        else:
            excluded.append({"record_ref": record_ref, "reason": "asset_reference_not_exact_match"})

    linked.sort(key=lambda x: (x["service_date"], x["record_ref"]))
    odometer_flags = []
    last_by_unit = {}
    for record in linked:
        value, unit = record["odometer_value"], record["odometer_unit"]
        if value is None:
            continue
        previous = last_by_unit.get(unit)
        if previous is not None and value < previous[1]:
            odometer_flags.append({
                "record_ref": record["record_ref"],
                "flag": "odometer_value_decreased",
                "unit": unit,
                "previous_value": previous[1],
                "current_value": value,
                "requires_human_review": True
            })
        last_by_unit[unit] = (record["record_ref"], value)

    return {
        "request_id": request_id,
        "skill_id": SKILL_ID,
        "skill_version": SKILL_VERSION,
        "status": "linked_records_draft_for_human_review",
        "target_asset_ref": target,
        "linked_records": linked,
        "linked_record_count": len(linked),
        "excluded_records": excluded,
        "excluded_record_count": len(excluded),
        "odometer_review_flags": odometer_flags,
        "human_review_required": True,
        "asset_identity_independently_verified": False,
        "service_history_completeness_verified": False,
        "record_authenticity_verified": False,
        "limitations": [
            "Records are linked only when caller-supplied asset references match exactly; no VIN decoding, fuzzy matching or identity resolution occurs.",
            "Source records, asset references, service events and odometer readings are not authenticated.",
            "Missing records cannot be inferred; this output does not establish a complete service history.",
            "Odometer decreases are review flags only and may reflect unit, instrument, replacement or data-entry differences.",
            "No diagnosis, warranty entitlement, compliance, safety, roadworthiness or return-to-service decision is made."
        ]
    }
