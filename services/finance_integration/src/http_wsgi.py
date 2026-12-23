"""WSGI hosting adapter for the AXIS Unified Finance API.

The host injects an authentication adapter backed by the AXIS OIDC verifier.
This module does not decode JWTs, establish identity, or trust tenant claims.
"""
from __future__ import annotations
import json
import re
import uuid
from http import HTTPStatus
from urllib.parse import parse_qs
from typing import Callable, Mapping
from finance_api import FinancePrincipal

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
MAX_BODY_BYTES = 256_000

class FinanceWSGIApplication:
    def __init__(self, *, api, authenticate: Callable, max_body_bytes: int = MAX_BODY_BYTES):
        if not callable(authenticate):
            raise TypeError("trusted OIDC authentication adapter required")
        if type(max_body_bytes) is not int or not 1 <= max_body_bytes <= 2_000_000:
            raise ValueError("invalid request body limit")
        self.api = api
        self.authenticate = authenticate
        self.max_body_bytes = max_body_bytes

    def __call__(self, environ, start_response):
        request_id = environ.get("HTTP_X_REQUEST_ID") or str(uuid.uuid4())
        if not isinstance(request_id, str) or not _ID.fullmatch(request_id):
            return self._send(start_response, 400, {"error":{"code":"invalid_request_id","message":"Invalid request ID"}}, "unknown")
        try:
            method = environ.get("REQUEST_METHOD", "GET").upper()
            if method not in {"GET", "POST"}:
                return self._send(start_response, 405, {"error":{"code":"method_not_allowed","message":"Method not allowed"}}, request_id, {"Allow":"GET, POST"})
            path = environ.get("PATH_INFO", "")
            if not isinstance(path, str) or len(path) > 512:
                return self._send(start_response, 400, {"error":{"code":"invalid_path","message":"Invalid request path"}}, request_id)
            auth = environ.get("HTTP_AUTHORIZATION", "")
            if not isinstance(auth, str) or not auth.startswith("Bearer ") or not auth[7:].strip():
                return self._send(start_response, 401, {"error":{"code":"unauthenticated","message":"Bearer token required"}}, request_id)
            token = auth[7:].strip()
            requested_tenant = environ.get("HTTP_X_TENANT_ID", "")
            if not isinstance(requested_tenant, str) or not _ID.fullmatch(requested_tenant):
                return self._send(start_response, 400, {"error":{"code":"tenant_context_required","message":"Tenant context required"}}, request_id)
            try:
                principal = self.authenticate(token, requested_tenant, request_id)
            except Exception:
                return self._send(start_response, 401, {"error":{"code":"unauthenticated","message":"Bearer token or tenant membership rejected"}}, request_id)
            if not isinstance(principal, FinancePrincipal):
                raise PermissionError("authentication adapter returned invalid principal")
            if principal.tenant_id != requested_tenant:
                raise PermissionError("authenticated tenant context mismatch")
            length_raw = environ.get("CONTENT_LENGTH") or "0"
            if not str(length_raw).isdigit():
                return self._send(start_response, 400, {"error":{"code":"invalid_content_length","message":"Invalid content length"}}, request_id)
            length = int(length_raw)
            if length > self.max_body_bytes:
                return self._send(start_response, 413, {"error":{"code":"payload_too_large","message":"Request body exceeds limit"}}, request_id)
            body = {}
            if length:
                if environ.get("CONTENT_TYPE","").split(";")[0].strip().lower() != "application/json":
                    return self._send(start_response, 415, {"error":{"code":"content_type_required","message":"application/json required"}}, request_id)
                raw = environ["wsgi.input"].read(length)
                try:
                    body = json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    return self._send(start_response, 400, {"error":{"code":"invalid_json","message":"Invalid JSON body"}}, request_id)
                if not isinstance(body, dict):
                    return self._send(start_response, 400, {"error":{"code":"invalid_json_shape","message":"JSON object required"}}, request_id)
            query_raw = parse_qs(environ.get("QUERY_STRING",""), keep_blank_values=True, strict_parsing=False)
            query = {k:v[-1] for k,v in query_raw.items()}
            result = self.api.dispatch(principal=principal, method=method, path=path,
                                       query=query, body=body, request_id=request_id)
            return self._send(start_response, result.status, result.body, request_id)
        except PermissionError:
            return self._send(start_response, 401, {"error":{"code":"unauthenticated","message":"Authentication or tenant membership rejected"}}, request_id)
        except Exception:
            return self._send(start_response, 500, {"error":{"code":"internal_error","message":"Finance API request failed"}}, request_id)

    @staticmethod
    def _send(start_response, status, payload, request_id, extra_headers=None):
        encoded = json.dumps(payload, separators=(",",":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
        try:
            phrase = HTTPStatus(status).phrase
        except ValueError:
            phrase = "Unknown"
        headers = [("Content-Type","application/json; charset=utf-8"),
                   ("Content-Length",str(len(encoded))),
                   ("Cache-Control","no-store"),
                   ("X-Content-Type-Options","nosniff"),
                   ("X-Request-ID",request_id)]
        headers.extend((extra_headers or {}).items())
        start_response(f"{status} {phrase}", headers)
        return [encoded]
