# AXIS Agent Role Catalogue

The package defines the canonical **16-agent role inventory**. Roles have stable IDs and responsibilities.

All roles are `proposed`, have no default tool scopes and have execution disabled. This is not a deployed autonomous-agent fleet. Each agent needs a separately reviewed workflow, model/tool policy, tenant boundary, evaluation suite, human approval gates, runtime integration and CI evidence before activation.

Run:
```sh
python -m unittest discover -s services/agent_registry/tests -p 'test_*.py' -v
```
