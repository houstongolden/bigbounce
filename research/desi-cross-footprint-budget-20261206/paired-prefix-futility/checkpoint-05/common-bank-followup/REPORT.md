# Error-estimator sensitivity across all seven DESI pairs

Applying the same full-bank component estimate to both allocations kept all 126 shell ratios below 1. The largest ratio was **0.989587** in trial 6 South. In all 14 banks, the largest common-bank ratio was at shell 9. The original nested-prefix estimator crossed the 1.05 ceiling at shell 8 in trial 7 South. The common-bank result at that shell was **0.915742**, and its worst shell in that same bank was shell 9 at **0.977650**.

The common-bank calculation isolates an allocation comparison under shared estimated moments. The nested-prefix calculation incorporates the difference between two estimated sets of moments because each allocation sees different cells. Neither calculation is a direct measurement of ground-truth Monte Carlo variance. This post hoc result documents sensitivity to the choice of statistic and does not change the stop. A prospective audit can freeze both statistics and compare them with empirical variance from independent repeat paints before attributing the difference to cosmology or revising the budget rule.

The script verified each bank SHA-256 and reproduced every original nested-prefix shell ratio before calculating the alternative. All banks use the same public DESI mock and leave the Air-held reserve untouched. No new paint or GPU run was required.

Replay with `python3 compare.py <14 archived raw files>` using NumPy and the matching gate JSON next to each raw file. The terminal summary lists the full experimental cohort. [Results](result.json) · [Stopping diagnosis](../failure-diagnostic/REPORT.md) · [Terminal archive](../REPORT.md)
