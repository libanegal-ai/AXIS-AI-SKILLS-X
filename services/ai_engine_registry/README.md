# AXIS AI Engine Registry

The canonical catalogue lists 30 proposed engines. The deterministic baseline implementations in `src/algorithms.py` provide 30 individually mapped, bounded analytical routines with per-engine test fixtures.

Run:
```sh
python -m unittest discover -s services/ai_engine_registry/tests -p 'test_*.py' -v
```

These are transparent baseline calculations over caller-supplied authorised evidence. They are not validated predictive models, calibrated risk scores, safety thresholds, certification, legal determinations or production model approvals. Domain experts must validate input semantics, measurement methods, thresholds, model quality and operational use before any engine is promoted beyond informational status.
