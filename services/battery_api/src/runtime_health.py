"""Small WSGI health wrapper; readiness checks the injected PostgreSQL pool."""
from __future__ import annotations
import json
from typing import Callable


class RuntimeHealth:
    def __init__(self, application, *, pool, timeout: float = 2.0):
        if not callable(application) or not callable(getattr(pool, "connection", None)):
            raise TypeError("WSGI application and PostgreSQL pool required")
        self.application = application
        self.pool = pool
        self.timeout = timeout

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "")
        if path == "/healthz":
            return self._respond(start_response, 200, {"status": "alive"})
        if path == "/readyz":
            try:
                with self.pool.connection(timeout=self.timeout) as connection:
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT 1")
                        if cursor.fetchone() != (1,):
                            raise RuntimeError("database readiness query failed")
                return self._respond(start_response, 200, {"status": "ready"})
            except Exception:
                return self._respond(start_response, 503, {"status": "not_ready"})
        return self.application(environ, start_response)

    @staticmethod
    def _respond(start_response, status, payload):
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        phrase = "OK" if status == 200 else "Service Unavailable"
        start_response(f"{status} {phrase}", [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
            ("X-Content-Type-Options", "nosniff"),
        ])
        return [body]
