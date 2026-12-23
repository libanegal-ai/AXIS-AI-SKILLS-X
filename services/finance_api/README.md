# AXIS Unified Finance API & Dashboard v1.0

Framework-neutral facade that routes to existing publisher reporting and finance operations services.

## Run tests
```sh
python -m unittest discover -s tests -p "test_*.py" -v
```

## Host adapters
Inject existing reporting methods, tenant-scoped exception queue reader, finance operations methods, authenticated principal and durable denial audit. The facade does not authenticate tokens itself.

## Dashboard
`apps/finance-dashboard/index.html` is a static same-origin reference UI. Configure the server to serve it and mount the API routes; no backend server is included.
