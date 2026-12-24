"use strict";
const test=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
require("../../apps/axis-universal-mobility-prototype/axis-api.js");
const create=globalThis.AxisApi.create;
const response=(status,data)=>({ok:status>=200&&status<300,status,headers:{get:()=>"req-test"},json:async()=>data});
test("requires trusted host adapters",()=>assert.throws(()=>create({}),/required/));
test("sends ephemeral bearer and tenant context",async()=>{let seen;const api=create({tokenProvider:async()=>"ephemeral",tenantRef:async()=>"tenant-a",fetchImpl:async(url,init)=>{seen={url,init};return response(200,{status:"ok"});}});assert.deepEqual(await api.health(),{status:"ok"});assert.equal(seen.init.headers.Authorization,"Bearer ephemeral");assert.equal(seen.init.headers["X-Axis-Tenant-ID"],"tenant-a");assert.equal(seen.init.credentials,"same-origin");assert.equal(seen.init.cache,"no-store");});
test("encodes impact asset reference",async()=>{let url;const api=create({tokenProvider:async()=>"t",tenantRef:async()=>"x",fetchImpl:async(u)=>{url=u;return response(200,{items:[]});}});await api.resilienceImpact("asset /?1");assert.match(url,/asset_ref=asset%20%2F%3F1$/);assert.throws(()=>api.resilienceImpact(""),/assetRef/);});
test("returns bounded server errors",async()=>{const api=create({tokenProvider:async()=>"t",tenantRef:async()=>"x",fetchImpl:async()=>response(403,{error:"permission_denied"})});await assert.rejects(api.health(),e=>e.status===403&&e.code==="permission_denied");});
test("fails closed on network and redirect errors",async()=>{const api=create({tokenProvider:async()=>"t",tenantRef:async()=>"x",fetchImpl:async()=>{throw Error("redirect");}});await assert.rejects(api.health(),e=>e.code==="network_or_redirect_error");});

test("browser tenant header matches the server identity gateway",()=>{const gateway=fs.readFileSync(path.join(__dirname,"../../services/identity/src/request_gateway.py"),"utf8");assert.match(gateway,/HTTP_X_AXIS_TENANT_ID/);assert.match(fs.readFileSync(path.join(__dirname,"../../apps/axis-universal-mobility-prototype/axis-api.js"),"utf8"),/X-Axis-Tenant-ID/);});
