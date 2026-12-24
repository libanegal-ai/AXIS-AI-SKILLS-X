# AXIS Product Surface Gateway

Defines the twelve canonical product-surface IDs and a fail-closed tenant/actor/permission-aware backend adapter gateway. Each surface has a unique backend adapter ID. Every request requires an authenticated principal, the surface-specific permission, a configured adapter and a successful audit write.

This is an integration boundary, not proof that all twelve production backends are deployed. Adapters must be bound to the existing tenant-aware services in a reviewed composition root; an unconfigured surface returns an error rather than falling back to demo data. The current gateway is read-only by design.

Run:
```sh
python -m unittest discover -s services/product_surface_gateway/tests -p 'test_*.py' -v
```
