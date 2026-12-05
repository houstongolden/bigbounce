# Symmetric mock reuse for a paired DESI contrast

![Synthetic rank-test false positives and power for split, naive, and symmetric training](rank-reuse.png)

With 48 nuisance coordinates and Gaussian noise, naive reuse rejected **31.93%** of true nulls at a nominal 5% threshold. The split and symmetric tests rejected **4.88%** and **5.18%**. At the prespecified 2.5-standard-deviation shift, symmetric reuse raised simulated power from **18.98%** to **40.68%**. The paired gain was **21.70 percentage points** with a Monte Carlo standard error of **0.66 points**. Under heteroskedastic t₅ noise, the 48-coordinate null rates were **5.43%**, **30.02%**, and **4.62%** for split, naive, and symmetric reuse, respectively. The corresponding power gain was **20.90 points** with a Monte Carlo standard error of **0.65 points**.

For a fixed, permutation-equivariant procedure, exchangeability of the full input rows implies exchangeability of their scores. Conditional on the unordered set of untied scores, the candidate is equally likely to occupy each rank. Counting ties as exceedances yields a conservative p-value. This is the full-conformal principle applied to one scalar contrast. The OLS deletion identity gives the leave-one-out residual as the full-fit residual divided by one minus the row leverage. Direct refits verified the identity to within 8.9 × 10⁻¹⁶ in the fixed numerical check. [Lei et al., distribution-free regression inference](https://arxiv.org/abs/1604.04173)

For DESI, the observation and mocks would need exchangeable full inputs under the null, compatible selection and window operators, and identical rules for profiling and failed fits. In this procedure the observed row participates in the training sets for the other rows. That matters for power under the alternative and prevents interpreting the rank as an effect size. The test concerns one candidate and does not certify a reusable fixed threshold. The existing DESI contrast remains exploratory. No reserved identities, observed sky measurements, or matched LRG files were used here.

The Pro ran this in 5.55 seconds wall time on CPU. An independent numerical rerun produced the same receipt. The [design was recorded before simulation](protocol.md), and [results.json](results.json) contains all four shifts, Monte Carlo intervals and the shortcut checks.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python evaluate.py results.json
python plot.py
```
