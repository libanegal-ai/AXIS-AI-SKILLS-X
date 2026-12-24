"""Strict WSGI runtime bootstrap for a host-integrated AXIS Battery deployment.

The host factory supplies trusted OIDC/account/membership/permission adapters and
a KMS-backed SignedTenantContext. This module never invents development secrets.
"""
from __future__ import annotations

import importlib
import os
from dataclasses import dataclass
from typing import Callable, Mapping

from psycopg_pool import ConnectionPool


@dataclass(frozen=True)
class RuntimeSettings:
    database_url: str
    host_factory: str
    environment: str
    pool_min_size: int
    pool_max_size: int
    pool_timeout: float
    connect_timeout: int

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "RuntimeSettings":
        source = os.environ if env is None else env
        database_url = source.get("AXIS_BATTERY_DATABASE_URL", "").strip()
        host_factory = source.get("AXIS_BATTERY_HOST_FACTORY", "").strip()
        environment = source.get("AXIS_BATTERY_ENVIRONMENT", "").strip().lower()
        if not database_url:
            raise RuntimeError("AXIS_BATTERY_DATABASE_URL is required")
        if not host_factory or ":" not in host_factory:
            raise RuntimeError("AXIS_BATTERY_HOST_FACTORY must be module:callable")
        if environment not in {"staging", "production"}:
            raise RuntimeError("AXIS_BATTERY_ENVIRONMENT must be staging or production")
        try:
            minimum = int(source.get("AXIS_BATTERY_POOL_MIN_SIZE", "1"))
            maximum = int(source.get("AXIS_BATTERY_POOL_MAX_SIZE", "10"))
            timeout = float(source.get("AXIS_BATTERY_POOL_TIMEOUT", "10"))
            connect_timeout = int(source.get("AXIS_BATTERY_CONNECT_TIMEOUT", "5"))
        except ValueError:
            raise RuntimeError("invalid PostgreSQL pool configuration") from None
        if minimum < 1 or maximum < minimum or maximum > 100:
            raise RuntimeError("PostgreSQL pool size must satisfy 1 <= min <= max <= 100")
        if not 1 <= timeout <= 120 or not 1 <= connect_timeout <= 30:
            raise RuntimeError("PostgreSQL timeouts are outside approved bounds")
        # Reject conninfo that disables TLS verification. A private CA may be
        # supplied with sslrootcert in the connection string/environment.
        lowered = database_url.lower().replace(" ", "")
        if "sslmode=disable" in lowered or "sslmode=allow" in lowered or "sslmode=prefer" in lowered:
            raise RuntimeError("PostgreSQL TLS verification cannot be disabled or downgraded")
        if "sslmode=" not in lowered and not lowered.startswith("postgresql://") and not lowered.startswith("postgres://"):
            raise RuntimeError("database URL must use PostgreSQL URI or conninfo format")
        return cls(database_url, host_factory, environment, minimum, maximum, timeout, connect_timeout)


def _load_factory(spec: str) -> Callable:
    module_name, separator, attribute = spec.partition(":")
    if not separator or not module_name or not attribute:
        raise RuntimeError("host factory must use module:callable syntax")
    try:
        factory = getattr(importlib.import_module(module_name), attribute)
    except Exception as exc:
        raise RuntimeError("unable to load trusted AXIS host factory") from exc
    if not callable(factory):
        raise RuntimeError("AXIS host factory is not callable")
    return factory


def create_application(env: Mapping[str, str] | None = None):
    """Create pool, invoke trusted host factory, and return a WSGI callable."""
    settings = RuntimeSettings.from_env(env)
    pool = ConnectionPool(
        conninfo=settings.database_url,
        min_size=settings.pool_min_size,
        max_size=settings.pool_max_size,
        timeout=settings.pool_timeout,
        kwargs={"connect_timeout": settings.connect_timeout},
        open=False,
        name="axis-battery-runtime",
    )
    try:
        pool.open(wait=True, timeout=settings.pool_timeout)
        with pool.connection(timeout=settings.pool_timeout) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                if cursor.fetchone() != (1,):
                    raise RuntimeError("PostgreSQL readiness query failed")
        factory = _load_factory(settings.host_factory)
        application = factory(pool=pool, settings=settings)
        if not callable(application):
            raise RuntimeError("host factory must return a WSGI callable")
        return application
    except Exception:
        pool.close()
        raise


# Gunicorn loads this object via services.battery_api.src.runtime:application.
application = create_application()
