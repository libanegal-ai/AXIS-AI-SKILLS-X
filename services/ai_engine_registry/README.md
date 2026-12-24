# AXIS AI Engine Catalogue

The package defines the canonical **30-engine inventory** with unique IDs, purpose, domain applicability, output classes and safe default state.

**Important:** this is a specification catalogue, not 30 implemented algorithms. Every engine is marked `proposed`, `specification_only` and `read_only`. An engine cannot be called, activated or described as implemented until its own algorithm, input/output schemas, evaluation fixtures, domain review, permissions and CI evidence are linked.

Run:
```sh
python -m unittest discover -s services/ai_engine_registry/tests -p 'test_*.py' -v
```
