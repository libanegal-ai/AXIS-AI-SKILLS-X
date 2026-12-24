# AXIS AI Engine Registry

The canonical catalogue lists 30 proposed engines and links each stable engine ID to a deterministic baseline routine in `src/algorithms.py`. The 30 routines have individual positive fixtures and are exercised by `tests/test_algorithms.py`.

Run:
```sh
python -m unittest discover -s services/ai_engine_registry/tests -p 'test_*.py' -v
```

These are transparent baseline calculations over caller-supplied authorised evidence. They are not validated predictive models, calibrated risk scores, safety thresholds, certification, legal determinations or production model approvals. Domain experts must validate input semantics, measurement methods, thresholds, model quality and operational use before any engine is promoted beyond informational status. The catalogue marks implementation as `baseline_implemented` while lifecycle remains `proposed`.
