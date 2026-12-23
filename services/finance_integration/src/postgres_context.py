"""PostgreSQL transaction boundary with signed AXIS tenant context.

The host supplies a DB-API connection factory and context signer. No database
driver, credentials, key material, or production connection is bundled here.
"""
from __future__ import annotations
from contextlib import contextmanager
from typing import Callable, Mapping, Any

_REQUIRED = ("axis.tenant_id", "axis.actor_id", "axis.context_id",
             "axis.context_key_id", "axis.context_signature")

class PostgresIntegrationError(RuntimeError):
    pass

class PostgresTenantTransactions:
    def __init__(self, *, connection_factory: Callable,
                 signed_context: Callable[[str,str,str], Mapping[str,str]]):
        if not callable(connection_factory) or not callable(signed_context):
            raise TypeError("database connection factory and signed context signer required")
        self.connection_factory = connection_factory
        self.signed_context = signed_context

    @contextmanager
    def transaction(self, *, tenant_id: str, actor_id: str, context_id: str):
        context = self.signed_context(tenant_id, actor_id, context_id)
        if not isinstance(context, Mapping) or set(context) != set(_REQUIRED):
            raise PostgresIntegrationError("complete signed tenant context required")
        expected = {"axis.tenant_id":tenant_id, "axis.actor_id":actor_id,
                    "axis.context_id":context_id}
        if any(context.get(k) != v for k,v in expected.items()):
            raise PostgresIntegrationError("signed context does not match request context")
        conn = self.connection_factory()
        try:
            cursor = conn.cursor()
            try:
                for key in _REQUIRED:
                    value = context[key]
                    if not isinstance(value,str) or not value:
                        raise PostgresIntegrationError("invalid signed context value")
                    cursor.execute("SELECT set_config(%s, %s, true)", (key,value))
            finally:
                close = getattr(cursor,"close",None)
                if callable(close): close()
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
