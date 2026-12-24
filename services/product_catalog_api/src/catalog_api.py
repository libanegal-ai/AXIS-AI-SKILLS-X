"""Authenticated read-only product catalogue APIs."""
class ProductCatalogAPIError(ValueError):pass
class TenantCatalogAPI:
 def __init__(self,*,store,permission,resource_name):
  method={"assets":"list_assets","skills":"list_versions","evidence":"list_evidence"}.get(resource_name)
  if method is None or not callable(getattr(store,method,None)):
   raise ProductCatalogAPIError("catalogue store contract required")
  if permission not in {"assets:read","skills:catalogue:read","evidence:read"}:raise ProductCatalogAPIError("unsupported permission")
  self.store,self.permission,self.resource=store,permission,resource_name
 def handle(self,*,principal,query):
  if not isinstance(principal,dict):return {"status":401,"body":{"error":"authentication_required"}}
  tenant,actor=principal.get("tenant_id"),principal.get("actor_id")
  if not isinstance(tenant,str) or not isinstance(actor,str):return {"status":403,"body":{"error":"invalid_authenticated_context"}}
  scopes=principal.get("scopes",())
  permissions=principal.get("permissions",())
  if self.permission not in scopes and self.permission not in permissions:
   return {"status":403,"body":{"error":"catalogue_read_permission_required"}}
  query=query if isinstance(query,dict) else {}
  try:
   limit=int(query.get("limit","50"));offset=int(query.get("offset","0"))
   if isinstance(query.get("limit","50"),bool) or not 1<=limit<=100:
    raise ValueError("limit out of range")
   if isinstance(query.get("offset","0"),bool) or not 0<=offset<=100000:
    raise ValueError("offset out of range")
   if self.resource=="assets":
    domain=query.get("mobility_domain")
    items=self.store.list_assets(tenant_id=tenant,mobility_domain=domain,limit=limit,offset=offset)
   elif self.resource=="skills":
    status=query.get("lifecycle_status")
    items=self.store.list_versions(tenant_id=tenant,limit=limit,offset=offset,lifecycle_status=status)
   else:
    items=self.store.list_evidence(tenant_id=tenant,limit=limit,offset=offset)
   return {"status":200,"body":{"items":items,"limit":limit,"offset":offset,"count":len(items),"tenant_ref":tenant}}
  except (ValueError,TypeError):
   return {"status":400,"body":{"error":"invalid_catalogue_query"}}
