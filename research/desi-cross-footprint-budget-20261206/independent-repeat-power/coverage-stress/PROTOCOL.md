# Stress-test false approvals in a planned DESI repeat-paint gate

The estimated 615 North–South repeat pairs provide an 80% joint-power bound under independent bivariate Gaussian repeat means and the planning ratios from public EZmock 1. Use synthetic paired means to test the Gaussian reference law and an asymptotic studentized covariance statistic under fixed deviations from that distribution. This is a component-level sensitivity analysis at the South shell 9 ceiling, 1.05. No paints, survey catalogues, or Air reserve are read.

Freeze reference SD one, correlation 0.82720, sample sizes 59, 247 and 615, and ratios 0.96006, 1.05 and 1.071. These ratios correspond to the projected pilot alternative, the null boundary, and a ratio 2% above the ceiling. Use 32,768 trials per case, in batches of 256, with independently spawned PCG64 streams per sample-size and distribution pair, based on seed 2026121017. Repeat all 615-bank cases using seed 2026121018 and 32,768 trials. Use the same draws across both test statistics and across ratios within a case. Include all cases and both seeds.

Construct standardized latent variables first, then map to S=X+cY and D=cY−X matching their analytic covariance matrix. Use four latent laws:

- Independent standard normal coordinates.
- The same normals multiplied by a common scale with squared scale W=3 divided by an independent chi-square-five draw.
- The same normals multiplied by a common scale with W=9 at probability 0.02 and W=(1−0.02×9)/0.98 otherwise.
- U=E−1 with E standard exponential and V=(U²−1−2U)/2. Both latent coordinates have variance one, mean zero and zero mutual covariance. Their dependence and skew provide an adversarial test beyond symmetric scale mixtures.

Compare the classic one-sided Gaussian correlation test on S and D with T equal to sqrt(n) times the sample mean of their centered products divided by the sample standard deviation of those products. Use t(n−2) for the Gaussian test and the standard normal reference for the product statistic. The second statistic estimates the variance of the covariance influence function for iid pairs with finite fourth moments. Finite-sample control is an empirical question. Report false approvals at and above the null boundary, power at the pilot alternative, Wilson 95% simulation intervals and paired disagreement counts. Intervals express simulation precision only. Also report the asymptotic Gaussian-test rejection rate at the boundary under each law using the analytic standardized product variance. Verify the exact Gaussian calculation at all ratios with the earlier paired-power method. Validate a bounded independent reduction using the centered square differences identity. Neither procedure is promoted to the real data workflow by this check.

[Paired variance test](https://doi.org/10.1093/biomet/31.1-2.13) · [Studentization for correlation under weaker null hypotheses](https://doi.org/10.1080/01621459.2016.1202117)
