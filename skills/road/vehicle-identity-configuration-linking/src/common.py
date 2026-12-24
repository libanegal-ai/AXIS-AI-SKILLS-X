"""Shared helpers for first-party AXIS Road Skills."""
import datetime, math

def _obj(v, keys):
    if not isinstance(v,dict) or set(v)!=set(keys): raise ValueError("object_fields_mismatch")
    return v

def _txt(v, field, maximum=512):
    if not isinstance(v,str) or not v.strip() or len(v)>maximum: raise ValueError(field+"_invalid")
    return v.strip()

def _timestamp(v, field):
    if not isinstance(v,str) or len(v)>64: raise ValueError(field+"_invalid")
    try: d=datetime.datetime.fromisoformat(v.replace("Z","+00:00"))
    except ValueError: raise ValueError(field+"_invalid") from None
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError(field+"_timezone_required")
    return d.isoformat().replace("+00:00","Z")
