"""Wrap a host PostgreSQL transaction factory with signed tenant/actor context."""
from __future__ import annotations
from contextlib import contextmanager
from typing import Callable
from signed_context import SignedTenantContext
from security import PolicyDenied

class SignedContextTransactionFactory:
 def __init__(self,*,base_transaction_factory:Callable,signer:SignedTenantContext,
              actor_resolver:Callable,context_id_factory:Callable|None=None):
  if not callable(base_transaction_factory) or not callable(actor_resolver):
   raise ValueError("base transaction factory and trusted actor resolver required")
  if not isinstance(signer,SignedTenantContext): raise ValueError("SignedTenantContext signer required")
  self._base=base_transaction_factory;self._signer=signer
  self._actor=actor_resolver;self._context_id=context_id_factory

 def __call__(self,*,tenant_id:str,actor_id:str|None=None):
  @contextmanager
  def transaction():
   trusted_actor_id=actor_id if actor_id is not None else self._actor()
   kwargs={}
   if self._context_id is not None: kwargs["context_id"]=self._context_id()
   signed=self._signer.build(tenant_id=tenant_id,actor_id=trusted_actor_id,**kwargs)
   # Base factory must begin the DB transaction before yielding the connection.
   with self._base(tenant_id=tenant_id) as connection:
    cursor=connection.cursor()
    self._signer.apply_transaction_local(cursor,signed)
    yield connection
  return transaction()
