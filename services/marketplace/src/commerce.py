"""AXIS marketplace commercial policy and usage-metering reference.

All persistence, registry lookups, entitlement checks, authorisation, audit and
payment settlement are host-injected. No payment credentials or provider APIs here.
"""
from __future__ import annotations
import hashlib,json,re
from dataclasses import dataclass
from typing import Any,Callable,Mapping,Sequence
from security import PolicyDenied

_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_CURRENCY=re.compile(r"^[A-Z]{3}$")
_MODELS={"per_call","subscription","one_time","enterprise_quote"}
@dataclass(frozen=True)
class Listing:
 listing_id:str
 skill_id:str
 version:str
 publisher_id:str
 title:str
 pricing_model:str
 currency:str
 unit_amount_minor:int
 status:str
 content_sha256:str
@dataclass(frozen=True)
class UsageCharge:
 event_id:str
 tenant_id:str
 actor_id:str
 listing_id:str
 units:int
 gross_minor:int
 tax_minor:int
 processor_fee_minor:int
 currency:str
 payload_sha256:str
@dataclass(frozen=True)
class RevenueAllocation:
 gross_minor:int
 tax_minor:int
 processor_fee_minor:int
 distributable_minor:int
 publisher_minor:int
 platform_minor:int
 currency:str

def allocate_revenue(*,gross_minor:int,tax_minor:int,processor_fee_minor:int,
                     publisher_share_bps:int,currency:str)->RevenueAllocation:
 values=(gross_minor,tax_minor,processor_fee_minor,publisher_share_bps)
 if any(type(v) is not int for v in values):raise PolicyDenied("amounts and basis points must be integers")
 if gross_minor<0 or tax_minor<0 or processor_fee_minor<0 or tax_minor+processor_fee_minor>gross_minor:
  raise PolicyDenied("invalid gross, tax or processor fee")
 if not 0<=publisher_share_bps<=10000:raise PolicyDenied("publisher share must be 0..10000 bps")
 if not isinstance(currency,str) or not _CURRENCY.fullmatch(currency):raise PolicyDenied("invalid currency")
 net=gross_minor-tax_minor-processor_fee_minor
 publisher=(net*publisher_share_bps)//10000
 return RevenueAllocation(gross_minor,tax_minor,processor_fee_minor,net,publisher,net-publisher,currency)

class MarketplaceCommerce:
 def __init__(self,*,registry_lookup:Callable[[str,str],Any],
              publisher_authorized:Callable[[str,str,str],bool],
              listing_insert:Callable[[Listing],bool],
              listing_get:Callable[[str],Listing|None],
              listing_update:Callable[[Listing],bool],
              entitlement_check:Callable[[str,str,str,str],bool],
              usage_get:Callable[[str,str],UsageCharge|None],
              commit_usage_bundle:Callable[[UsageCharge,RevenueAllocation,Mapping[str,Any]],bool],
              audit:Callable[[Mapping[str,Any]],bool],
              publisher_share_bps:int=8000):
  callbacks=(registry_lookup,publisher_authorized,listing_insert,listing_get,listing_update,entitlement_check,usage_get,commit_usage_bundle,audit)
  if not all(callable(x) for x in callbacks):raise ValueError("all marketplace host adapters are required")
  if type(publisher_share_bps) is not int or not 0<=publisher_share_bps<=10000:raise ValueError("invalid publisher share")
  self.registry_lookup=registry_lookup;self.publisher_authorized=publisher_authorized
  self.listing_insert=listing_insert;self.listing_get=listing_get;self.listing_update=listing_update
  self.entitlement_check=entitlement_check;self.usage_get=usage_get
  self.commit_usage_bundle=commit_usage_bundle;self.audit=audit;self.publisher_share_bps=publisher_share_bps

 def create_listing(self,*,listing_id:str,skill_id:str,version:str,actor_id:str,
                    title:str,pricing_model:str,currency:str,unit_amount_minor:int)->Listing:
  if not all(isinstance(x,str) and _ID.fullmatch(x) for x in (listing_id,skill_id,version,actor_id)):
   raise PolicyDenied("invalid listing, Skill, version or actor identifier")
  if not isinstance(title,str) or not title.strip() or len(title)>160:raise PolicyDenied("listing title required")
  if pricing_model not in _MODELS:raise PolicyDenied("unsupported pricing model")
  if not isinstance(currency,str) or not _CURRENCY.fullmatch(currency):raise PolicyDenied("currency must be ISO 4217 code")
  if type(unit_amount_minor) is not int or unit_amount_minor<0:raise PolicyDenied("price must be non-negative integer minor units")
  skill=self.registry_lookup(skill_id,version)
  if skill is None:raise PolicyDenied("registered Skill version not found")
  status=getattr(skill,"status",None)
  publisher=getattr(skill,"publisher_id",None)
  digest=getattr(skill,"content_sha256",None)
  manifest=getattr(skill,"manifest",None)
  if not isinstance(skill,Mapping):
   # Permit immutable registry dataclass records as well as mapping adapters.
   pass
  else:
   status=skill.get("status");publisher=skill.get("publisher_id");digest=skill.get("content_sha256");manifest=skill.get("manifest")
  if status!="published":raise PolicyDenied("only published Skill versions may be listed")
  if not isinstance(manifest,Mapping):raise PolicyDenied("registry manifest unavailable")
  lic=manifest.get("licensing",{})
  if lic.get("commercialUseAllowed") is not True:raise PolicyDenied("commercial use is not authorised by the Skill licence")
  if not lic.get("spdxExpression") or lic.get("thirdPartyMaterialsReviewed") is not True:
   raise PolicyDenied("licence expression and third-party rights review required")
  if not isinstance(publisher,str) or not isinstance(digest,str) or not re.fullmatch(r"[0-9a-f]{64}",digest):
   raise PolicyDenied("publisher identity or content digest unavailable")
  if self.publisher_authorized(actor_id,publisher,"marketplace.list") is not True:raise PolicyDenied("publisher listing permission denied")
  item=Listing(listing_id,skill_id,version,publisher,title.strip(),pricing_model,currency,unit_amount_minor,"active",digest)
  if self.listing_insert(item) is not True:raise PolicyDenied("listing exists or persistence failed")
  if self.audit({"event":"marketplace.listing.created","listing_id":listing_id,"skill_id":skill_id,"version":version,"publisher_id":publisher}) is not True:
   raise PolicyDenied("listing audit persistence failed")
  return item

 def set_listing_status(self,*,listing_id:str,actor_id:str,target:str,reason:str)->Listing:
  item=self.listing_get(listing_id)
  if item is None:raise PolicyDenied("listing not found")
  if target not in {"paused","active","withdrawn"} or not isinstance(reason,str) or not reason.strip() or len(reason)>500:
   raise PolicyDenied("invalid listing status or reason")
  if self.publisher_authorized(actor_id,item.publisher_id,"marketplace.manage") is not True:
   raise PolicyDenied("listing management permission denied")
  if item.status=="withdrawn" and target!="withdrawn":raise PolicyDenied("withdrawn listing is terminal")
  updated=Listing(item.listing_id,item.skill_id,item.version,item.publisher_id,item.title,item.pricing_model,item.currency,item.unit_amount_minor,target,item.content_sha256)
  if self.audit({"event":"marketplace.listing.status_changed","listing_id":listing_id,"from":item.status,"to":target,"reason":reason,"actor_id":actor_id}) is not True:
   raise PolicyDenied("listing audit failed")
  if self.listing_update(updated) is not True:raise PolicyDenied("listing persistence failed")
  return updated

 def record_usage(self,*,event_id:str,tenant_id:str,actor_id:str,listing_id:str,
                  units:int,tax_minor:int=0,processor_fee_minor:int=0)->tuple[UsageCharge,RevenueAllocation]:
  if not all(isinstance(x,str) and _ID.fullmatch(x) for x in (event_id,tenant_id,actor_id,listing_id)):
   raise PolicyDenied("invalid usage identifiers")
  if type(units) is not int or units<1 or units>1_000_000:raise PolicyDenied("units must be 1..1000000")
  existing=self.usage_get(tenant_id,event_id)
  if existing is not None:
   if existing.listing_id!=listing_id or existing.actor_id!=actor_id or existing.units!=units:
    raise PolicyDenied("usage idempotency conflict")
   allocation=allocate_revenue(gross_minor=existing.gross_minor,tax_minor=existing.tax_minor,
    processor_fee_minor=existing.processor_fee_minor,publisher_share_bps=self.publisher_share_bps,currency=existing.currency)
   return existing,allocation
  listing=self.listing_get(listing_id)
  if listing is None or listing.status!="active":raise PolicyDenied("listing unavailable")
  if listing.pricing_model!="per_call":raise PolicyDenied("this metering endpoint only bills per_call listings")
  if self.entitlement_check(tenant_id,actor_id,listing.skill_id,listing.version) is not True:
   raise PolicyDenied("tenant has no valid entitlement")
  gross=listing.unit_amount_minor*units
  if gross>9_000_000_000_000_000:raise PolicyDenied("charge exceeds supported integer range")
  allocation=allocate_revenue(gross_minor=gross,tax_minor=tax_minor,processor_fee_minor=processor_fee_minor,
   publisher_share_bps=self.publisher_share_bps,currency=listing.currency)
  payload={"event_id":event_id,"tenant_id":tenant_id,"actor_id":actor_id,"listing_id":listing_id,"units":units}
  charge=UsageCharge(event_id,tenant_id,actor_id,listing_id,units,gross,tax_minor,processor_fee_minor,
   listing.currency,hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest())
  audit={"event":"marketplace.usage.metered","event_id":event_id,"tenant_id":tenant_id,"listing_id":listing_id,
   "units":units,"gross_minor":gross,"currency":listing.currency}
  # Host must atomically persist idempotency, usage, ledger allocations and audit.
  if self.commit_usage_bundle(charge,allocation,audit) is not True:raise PolicyDenied("atomic usage, ledger and audit commit failed")
  return charge,allocation
