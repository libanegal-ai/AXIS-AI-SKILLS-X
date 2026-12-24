"""Authenticated read-only product catalogue APIs."""
class ProductCatalogAPIError(ValueError):pass
class TenantCatalogAPI:
 def __init__(self,*,store,permission,resource_name):
  if not callable(getattr(store,"list_assets" if resource_name=="assets" else "list_versions",None)):
   raise ProductCatalogAPIError("catalogue store contract required")
  if permission not in {"assets:read","skills:catalogue:read"}:raise ProductCatalogAPIError("unsupported permission")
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
   if self.resource=="assets":
    domain=query.get("mobility_domain")
    items=self.store.list_assets(tenant_id=tenant,mobility_domain=domain,limit=limit,offset=offset)
   else:
    status=query.get("lifecycle_status")
    items=self.store.list_versions(tenant_id=tenant,limit=limit,offset=offset,lifecycle_status=status)
   return {"status":200,"body":{"items":items,"limit":limit,"offset":offset,"count":len(items),"tenant_ref":tenant}}
  except (ValueError,TypeError):
   return {"status":400,"body":{"error":"invalid_catalogue_query"}}
