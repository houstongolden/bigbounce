# Symmetric covariance reuse for a single paired-contrast rank test

This synthetic check asks whether a fully symmetric training rule can use 99 mock rows and one candidate without the false-positive inflation caused by evaluating the mocks on their own training residuals. No DESI files or mock identities enter the experiment.

Model the scalar contrast as a fixed linear combination of d nuisance coordinates plus a residual. Use d = 12 and d = 48. Draw nuisance coordinates independently from standard normals. Use a coefficient vector with all entries 1/sqrt(d). Draw independent standard-normal residuals in the first model. In the second model draw variance-one Student-t residuals with five degrees of freedom and multiply them by (1 + 0.5 |z₁|)/sqrt(1.25 + sqrt(2/π)). This makes the marginal residual variance one while making it depend on a measured nuisance coordinate. Only the last row receives an added contrast of 0, 1, 2.5, or 4 in units of the marginal residual standard deviation.

For each of the four dimension/noise combinations draw 6,000 independent samples of 100 rows. Use NumPy PCG64 with seeds 612051 through 612054 in dimension-major order, Gaussian first. Apply the four shifts to the same draws within each combination. Compare three prespecified absolute-residual ranks, using ties as exceedances and significance level 0.05.

1. Split fit. Use rows 1–60 to fit intercept and nuisance slopes. Rank row 100 against rows 61–99 with the same fitted predictor.
2. Naive reuse. Fit rows 1–99. Rank the out-of-training residual of row 100 against the in-training residuals of rows 1–99.
3. Symmetric reuse. For each of the 100 rows, fit intercept and nuisance slopes on the other 99 rows. Rank the absolute residual of row 100 among all 100 leave-one-out residuals. Check the shortcut against direct refits and test invariance to permutation and conservative tie treatment.

Record rejection counts, Wilson 95% intervals, and the paired symmetric-versus-split power difference with its Monte Carlo standard error. Measure wall-clock time on the Pro. Synthetic power is specific to the chosen models. The exact rank argument needs exchangeability of full estimator inputs and identical treatment of the candidate and mock rows, including any nuisance training and optimization rules. It controls one test marginally, not the future false-positive rate of a fixed threshold. It does not establish exchangeability or a revised p-value for the already inspected DESI sky.
