# AXIS Agent Registry

The 16-role catalogue now has explicit one-step workflow definitions and a governed executor. Every tool scope is proposed, checked by a host authorizer on every call, and paired with a human approval bound to tenant, actor, workflow step and exact input digest. Result/audit persistence is mandatory and idempotency prevents duplicate dispatch.

All workflows are read-only in this baseline. No agent has ambient tools, autonomous authority, direct network access or permission to issue safety-critical commands.

Run:
```sh
python -m unittest discover -s services/agent_registry/tests -p 'test_*.py' -v
```
