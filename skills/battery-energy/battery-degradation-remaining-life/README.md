# AX-BAT-05

Local reference package for descriptive battery capacity degradation analysis.

Run tests from this directory with:

```sh
python -m unittest discover -s tests -v
```

This package performs deterministic linear regression over supplied synthetic or authorised observations. It does not validate the electrochemical model or independently verify measurements. RUL is emitted only when the caller supplies an explicit threshold and evidence window is sufficient. No production, safety or commercial-use claim is made.
