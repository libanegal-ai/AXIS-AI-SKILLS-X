# FND-006 Limitations

- This version is an exploratory ordinary least squares (OLS) baseline, not a trained, calibrated or independently validated AI/ML model.
- Regression uses observation index; irregular time gaps are not represented as elapsed time.
- At least three observations are required, but this minimum does not establish statistical adequacy.
- In-sample mean absolute error (MAE) is descriptive only. It is not a prediction interval, calibrated confidence score or future error guarantee.
- No seasonality, autocorrelation, causal drivers, structural breaks, sensor drift, missingness mechanisms or domain physics are modelled.
- Forecast extrapolation can be unreliable, especially outside the observed range.
- No universal mobility or battery safety thresholds are used or inferred.
- Safety-critical declared use blocks forecast generation. Other uses still require qualified human review and separate validation.
- Host systems are responsible for schema enforcement, authentication, authorisation, tenant isolation, storage, retention and monitoring.
- Source code and test definitions do not prove execution, backtesting, deployment, security assurance or domain validation.
