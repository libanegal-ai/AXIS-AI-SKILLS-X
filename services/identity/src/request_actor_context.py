"""Concurrency-safe request-scoped actor context for signed DB transactions."""
from __future__ import annotations
from contextvars import ContextVar
from contextlib import contextmanager
from uuid import UUID
from security import PolicyDenied

class RequestActorContext:
    def __init__(self):
        self._actor=ContextVar("axis_request_actor_id",default=None)

    def current_actor_id(self)->str:
        actor=self._actor.get()
        if not isinstance(actor,str):
            raise PolicyDenied("authenticated request actor context required")
        try:return str(UUID(actor))
        except (ValueError,TypeError,AttributeError):
            raise PolicyDenied("invalid authenticated request actor") from None

    @contextmanager
    def bind(self,actor_id:str):
        try:canonical=str(UUID(actor_id))
        except (ValueError,TypeError,AttributeError):
            raise PolicyDenied("authenticated actor UUID required") from None
        token=self._actor.set(canonical)
        try:yield
        finally:self._actor.reset(token)
