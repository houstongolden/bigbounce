# What a 499-mock holdout can certify

![Distribution of the fixed threshold's false-positive rate and audit sample sizes](finite-holdout.png)

**One test of the sky.** With a development score fixed in advance and 499 exchangeable continuous null scores, the usual 5% rank test uses the 25th highest score. It has 5% false-positive probability over calibration and test draws. That is the relevant guarantee for a single exchangeable rank test. The calibration set can still matter when the same fitted threshold will be reused.

**A threshold to reuse.** Across fresh calibration sets, 47.54% of thresholds chosen at ordinary rank 25 have a conditional false-positive rate above 5%. The central 95% of these conditional rates spans 3.27%–7.07%. Choosing rank 17 lowers the probability of exceeding 5% to 3.50%, and lowers the marginal false-positive rate to 3.40%. Rank 18 would exceed the prespecified 5% tolerance. This change trades rejection opportunities for a fixed-threshold guarantee. The signal power lost in the actual estimator still needs independent injection tests.

For a continuous null CDF F, the frozen threshold T yields conditional size p=1−F(T). The probability integral transform makes p the kth smallest among N uniforms, giving Beta(k,N+1−k). The probability that p exceeds 0.05 is the lower binomial tail at k−1. Ties with strict rejection can make the continuous rank rule conservative. A null mixture and its components need separate justification if the result is meant to apply inside each component.

**An audit of a frozen rule.** With 499 independent evaluation realizations in one cell, 16 or fewer false positives certify a rate below 5% at one-sided level 0.05. If the true rate is 3%, that passes only 66.85% of the time. For the single claim that every prespecified cell passes, rejecting all component nulls controls the error at 5% under any dependence. This follows because if any cell fails the size requirement, wrongly certifying every cell entails wrongly certifying at least that cell. A simultaneous set of one-sided upper bounds for individual cells is a different deliverable. Across 54 cells, a Bonferroni construction lowers the cutoff to 10 false positives per 499 and the per-cell pass probability to 11.62% at a true 3% rate. [Exact binomial intervals](https://doi.org/10.1093/biomet/26.4.404)

| True rate in each cell | One cell | Four cells | 54 cells |
| --- | ---: | ---: | ---: |
| 2% | 311 | 458 | 717 |
| 3% | 832 | 1,237 | 1,919 |
| 4% | 3,701 | 5,560 | 8,777 |

The table gives the first independent sample size **per cell** at which the dependence-agnostic lower bound on certifying all cells reaches 90%, using component tests at level 0.05. This is a sufficient planning calculation based on the union bound for failed audits. A common set of phases across cells can support the bound if each cell has independent realizations and bona fide null draws. The table does not require independent draws across cells. Discrete rejection cutoffs can make exact pass probability drop locally with N, so the scan uses every integer and an eventual chosen N still needs its own calculation.

The planned 499-mock reserve addresses the existing single rank test. Under the 3% design scenario it cannot support the proposed 90% certification target across the nuisance grid. Keep the primary statistic and the intended guarantee explicit before allocating phases. The calculation gives no coverage claim between cells, no inference on the sky, and no evidence that the actual false-positive rate equals any row of the table.

Codex ran the calculation on the Pro with SciPy 1.18.1 and independently checked the selected cutoff boundaries using exact rational arithmetic. In a tool-free targeted review, Claude Code on first-party OAuth (claude-opus-5-5) independently derived the rank law, identified the candidate cutoff and agreed on the distinction between the all-cells claim and simultaneous bounds. Its approximate borderline probability was replaced by the exact calculation. No catalog outcomes were read and no compute rental was required.

[Prespecified protocol](finite-holdout-protocol.md) · [Exact calculations](finite_holdout.py) · [Result table](finite-holdout-results.json) · [Figure source](plot_finite_holdout.py)
