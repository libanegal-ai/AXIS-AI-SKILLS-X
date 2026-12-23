"""AXIS Universal Skills Registry policy engine.

Persistence, JSON Schema validation, publisher authorization and evidence review are
host-injected adapters. This reference keeps immutable version records and fail-closed
lifecycle policy; it is not a deployed registry database.
"""
from __future__ import annotations
import hashlib,json,re
from dataclasses import dataclass
from typing import Any,Callable,Mapping,Sequence
from security import PolicyDenied

_ID=re.compile(r"^[a-z0-9][a-z0-9._-]{2,127}$")
_SEMVER=re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$")
_TRANSITIONS={"draft":{"under_review","revoked"},"under_review":{"draft","approved_for_testing","revoked"},
 "approved_for_testing":{"under_review","published","revoked"},"published":{"deprecated","revoked"},
 "deprecated":{"revoked"},"revoked":set()}
_PUBLIC={"published","deprecated"}
@dataclass(frozen=True)
class SkillVersion:
 skill_id:str
 version:str
 publisher_id:str
 content_sha256:str
 manifest:Mapping[str,Any]
 status:str
 visibility:str
@dataclass(frozen=True)
class RegistryPage:
 items:tuple[SkillVersion,...]
 next_cursor:str|None
 total:int

def _semver(v:str)->tuple:
 m=_SEMVER.fullmatch(v) if isinstance(v,str) else None
 if not m: raise PolicyDenied("invalid semantic version")
 major,minor,patch,pre,build=m.groups()
 # prereleases sort before the corresponding stable version.
 prekey=(1,) if pre is None else (0,tuple((0,int(x)) if x.isdigit() else (1,x) for x in pre.split(".")))
 return int(major),int(minor),int(patch),prekey

def _canonical(manifest:Mapping[str,Any])->bytes:
 try:return json.dumps(manifest,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
 except (TypeError,ValueError):raise PolicyDenied("manifest is not canonical JSON")

class UniversalSkillsRegistry:
 def __init__(self,*,validate_manifest:Callable[[Mapping[str,Any]],bool],
              insert_immutable:Callable[[SkillVersion],bool],
              get_version:Callable[[str,str],SkillVersion|None],
              list_versions:Callable[[],Sequence[SkillVersion]],
              transition_record:Callable[[str,str,str,str,str],bool],
              publisher_authorized:Callable[[str,str,str],bool],
              publication_evidence:Callable[[SkillVersion],bool]):
  callbacks=(validate_manifest,insert_immutable,get_version,list_versions,transition_record,publisher_authorized,publication_evidence)
  if not all(callable(x) for x in callbacks):raise ValueError("all registry host adapters are required")
  self.validate_manifest=validate_manifest;self.insert_immutable=insert_immutable;self.get_version=get_version
  self.list_versions=list_versions;self.transition_record=transition_record
  self.publisher_authorized=publisher_authorized;self.publication_evidence=publication_evidence

 def register(self,*,manifest:Mapping[str,Any],actor_id:str,visibility:str="public")->SkillVersion:
  if not isinstance(manifest,Mapping) or self.validate_manifest(manifest) is not True:raise PolicyDenied("manifest schema validation failed")
  skill=manifest.get("skill",{});pub=manifest.get("publisher",{});life=manifest.get("lifecycle",{})
  sid=skill.get("id");version=skill.get("version");publisher=pub.get("publisherId")
  if not all(isinstance(x,str) for x in (sid,version,publisher,actor_id)) or not _ID.fullmatch(sid):raise PolicyDenied("invalid Skill or publisher identity")
  _semver(version)
  if life.get("status")!="draft":raise PolicyDenied("new registry versions must begin in draft")
  if visibility not in ("public","private"):raise PolicyDenied("invalid registry visibility")
  if self.publisher_authorized(actor_id,publisher,"skills.register") is not True:raise PolicyDenied("publisher registration denied")
  content=hashlib.sha256(_canonical(manifest)).hexdigest()
  item=SkillVersion(sid,version,publisher,content,json.loads(_canonical(manifest)),"draft",visibility)
  if self.insert_immutable(item) is not True:raise PolicyDenied("Skill version already exists or persistence failed")
  if self.transition_record(sid,version,actor_id,"","draft") is not True:raise PolicyDenied("registry audit persistence failed")
  return item

 def transition(self,*,skill_id:str,version:str,target:str,actor_id:str,reason:str)->SkillVersion:
  current=self.get_version(skill_id,version)
  if current is None:raise PolicyDenied("Skill version not found")
  if target not in _TRANSITIONS.get(current.status,set()):raise PolicyDenied("invalid lifecycle transition")
  if not isinstance(reason,str) or not reason.strip() or len(reason)>500:raise PolicyDenied("transition reason required")
  if self.publisher_authorized(actor_id,current.publisher_id,"skills.lifecycle.manage") is not True:raise PolicyDenied("lifecycle permission denied")
  if target=="published":
   lic=current.manifest.get("licensing",{})
   if not lic.get("spdxExpression") or lic.get("thirdPartyMaterialsReviewed") is not True:
    raise PolicyDenied("licence and third-party rights review required before publication")
   if self.publication_evidence(current) is not True:raise PolicyDenied("publication evidence gate not met")
  if self.transition_record(skill_id,version,actor_id,current.status,target+":"+reason) is not True:
   raise PolicyDenied("lifecycle audit persistence failed")
  updated=SkillVersion(current.skill_id,current.version,current.publisher_id,current.content_sha256,current.manifest,target,current.visibility)
  return updated

 def get(self,*,skill_id:str,version:str,tenant_id:str|None=None)->SkillVersion|None:
  item=self.get_version(skill_id,version)
  if item is None:return None
  if item.visibility=="private" and (tenant_id is None or item.manifest.get("metadata",{}).get("tenantId")!=tenant_id):return None
  if item.status not in _PUBLIC:return None
  return item

 def discover(self,*,query:str="",domain:str|None=None,category:str|None=None,tags:Sequence[str]=(),
              limit:int=20,cursor:str|None=None,tenant_id:str|None=None)->RegistryPage:
  if not isinstance(query,str) or len(query)>200:raise PolicyDenied("invalid discovery query")
  if not isinstance(limit,int) or limit<1 or limit>100:raise PolicyDenied("page size must be 1..100")
  if cursor is not None and (not isinstance(cursor,str) or not cursor.isdigit()):raise PolicyDenied("invalid page cursor")
  q=query.casefold().strip();matched=[]
  for item in self.list_versions():
   if item.status not in _PUBLIC:continue
   if item.visibility=="private" and (tenant_id is None or item.manifest.get("metadata",{}).get("tenantId")!=tenant_id):continue
   s=item.manifest.get("skill",{})
   hay=" ".join([str(s.get("id","")),str(s.get("name","")),str(s.get("summary","")),str(s.get("description","")),*s.get("tags",[])]).casefold()
   if q and q not in hay:continue
   if domain and s.get("domain")!=domain:continue
   if category and s.get("category")!=category:continue
   if not set(tags).issubset(set(s.get("tags",[]))):continue
   matched.append(item)
  matched.sort(key=lambda x:(x.skill_id,_semver(x.version)),reverse=False)
  start=int(cursor or "0");page=tuple(matched[start:start+limit]);end=start+len(page)
  return RegistryPage(page,str(end) if end<len(matched) else None,len(matched))
