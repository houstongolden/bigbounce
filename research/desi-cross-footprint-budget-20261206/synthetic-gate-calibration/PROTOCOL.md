# Prospective DESI prefix-estimator calibration with known variance

Compare the frozen nested-prefix standard-error ratio with a shared estimate of the crossed variance components. Use the prior 32 QSO / 32 LRG and 48 QSO / 24 LRG allocations and a 48×32 crossed bank. Read synthetic arrays only. Public EZmock 1 observations motivated the test but are excluded from the simulation and scoring. Air retains custody of the independent DESI mock reserve.

## Generating model and cases

A cell is `sqrt(A) Z_i + sqrt(B) W_j + sqrt(C) U_i V_j`, with four independent iid streams that have mean zero and variance one. They are either standard Gaussian or standardized Student t with five degrees of freedom. The random interaction uses both axes but is uncorrelated across distinct cells because each centered axis factor has mean zero. The true variance of the mean of an n×m prefix is therefore `A/n + B/m + C/(nm)`.

Set baseline variance to 1 and use baseline proportions pA, pB, pC. The true squared SE ratio is `(2/3)pA+(4/3)pB+(8/9)pC`. For both input families use true ratios 0.92, 0.98, 1.02 and 1.08 at pC=0.25. Add one interaction-heavy case per family with true ratio 0.98 and pC=0.60. Use the two pure Gaussian tracer cases as checks against the exact beta-law benchmarks. The twelve cases receive equal reporting prominence. They are deliberate stress cases with no empirical population weighting.

## Frozen outcomes

Run 16,384 replicates per case in batches of 128 from NumPy PCG64 with root seed 2026121001 and separate streams for each case and axis. Both estimators receive the same bank. Estimate crossed components with untruncated signed ANOVA moments. The nested estimate fits moments on each allocation's prefix. The common-bank estimate fits moments once using all 48×32 cells and applies the two allocation weights.

For each case report valid estimates, mean log-ratio error, root mean square log-ratio error and wrong calls at ceilings 0.95 and 1.05. Decisions use the analytic true ratio. Score nonfinite or nonpositive marginal variance as an invalid estimate, produce no decision for it, and include it in an operational failure count. Compare both estimators on paired replicates and report how often each alone is wrong. Include 95% Wilson intervals for each marginal wrong-call rate and paired 95% normal intervals for their difference when there are discordant calls. These intervals describe simulation precision by cell without simultaneous coverage. There is no global winner test or data-driven case selection.

Every fixed case runs unless a numerical or infrastructure failure invalidates the experiment. Check the measured variance of both sampled prefix means against their analytic truth within 8% relative error. Independently check the two pure Gaussian gate rates against the exact beta-law probabilities within five binomial standard errors. Confirm byte reproducibility from a second run. All sampling, timing and comparisons are local CPU work. This is a scalar-shell benchmark with a factorized interaction. It does not estimate a DESI pass rate, multi-shell joint error, timing reliability, cross-mock transfer or cosmological bias.

Crossed effects background is given by [Owen and Eckles (2012)](https://doi.org/10.1214/12-AOAS547). The earlier frozen stop stands.
