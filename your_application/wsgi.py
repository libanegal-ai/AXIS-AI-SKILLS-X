"""AXIS Battery & Energy public demo host.

This WSGI application serves the explicitly-labelled reference dashboard only.
It does not provide an authenticated API, execute Skills, store data, or control
battery equipment. Production API routes remain unavailable until a trusted
OIDC/tenant host and approved persistence adapters are deployed.
"""
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
DASHBOARD = ROOT / "apps" / "battery-energy-dashboard" / "index.html"

def application(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET").upper()
    path = urlsplit(environ.get("PATH_INFO", "/")).path

    if method not in {"GET", "HEAD"}:
        body = b'{"error":"method_not_allowed"}'
        start_response("405 Method Not Allowed", [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Allow", "GET, HEAD"),
            ("Cache-Control", "no-store"),
        ])
        return [body]

    if path == "/healthz":
        body = b'{"status":"ok","service":"axis-reference-dashboard","api":"not_configured"}'
        start_response("200 OK", [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
        ])
        return [b"" if method == "HEAD" else body]

    if path not in {"/", "/index.html"}:
        body = b'{"error":"not_found"}'
        start_response("404 Not Found", [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
        ])
        return [body]

    try:
        body = DASHBOARD.read_bytes()
    except OSError:
        body = b"AXIS dashboard asset unavailable"
        start_response("503 Service Unavailable", [
            ("Content-Type", "text/plain; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
        ])
        return [body]

    headers = [
        ("Content-Type", "text/html; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Cache-Control", "no-store"),
        ("X-Content-Type-Options", "nosniff"),
        ("Referrer-Policy", "no-referrer"),
        ("X-Frame-Options", "DENY"),
        ("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"),
    ]
    start_response("200 OK", headers)
    return [b"" if method == "HEAD" else body]
