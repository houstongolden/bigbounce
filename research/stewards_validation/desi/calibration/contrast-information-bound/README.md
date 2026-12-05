# What can any honest contrast set exclude?

When one region has zero response to primordial non-Gaussianity, any method with 95% coverage across the admitted parameters must keep **at least 48.84%** of this contrast grid on average at the tested reference. When both regions have zero response, the exact floor is **95%**. Giving the estimator more independent draws from the same covariance law cannot remove either limit.

![Expected contrast-grid size alongside the information bound](information-bound.png)

| Reference biases (low, high) | True amplitudes | Expected grid retained, lower bound¹ | Physical method, 16 draws | Physical method, 401 draws |
|---|---|---:|---:|---:|
| 2.3, 2.6 | 0, 0 | 3.46% | 60.0% | 36.3% |
| 2.3, 2.6 | −50, +50 | 3.85% | 65.4% | 43.9% |
| 1.6, 2.6 | −50, +50 | 48.84% | 68.8% | 56.4% |
| 1.6, 1.6 | 0, 0 | 95% exactly | — | — |

¹ Numerical lower bounds rounded down. The two right-hand columns are Monte Carlo means from 128 inversions per cell of the [physical confidence-set experiment](../physical-confidence-set/). A difference between columns is room left by this bound. It gives no guarantee a procedure can attain the bound. All results use a fixed synthetic Gaussian noise model and the development survey response.

For one tested difference δ, consider the event that the reported set contains δ. Uniform coverage requires its probability to be at least 0.95 under **every** feasible parameter that produces δ. For a feasible alternative whose mean is a whitened distance d from the reference, the smallest reference probability for that event in the simple two-law comparison is Φ(Φ⁻¹(0.95)−d). This follows by projecting onto the Gaussian likelihood-ratio direction. Summing over the 601 differences bounds the expected number retained. Independent auxiliary training with the same distribution under both parameters cancels from the likelihood ratio. A change in the actual data or training law demands a new comparison. [Neyman and Pearson (1933)](https://doi.org/10.1098/rsta.1933.0009)

The low-region response vanishes at b=p=1.6. Keeping the high amplitude fixed then gives 301 differences with the same data law. These alone force inclusion of at least 285.95 grid points on average. Nearby alternatives raise the bound to 293.58. When both regions have b=p, all 601 differences have the same law, giving 570.95 points by the same argument. This is a statement about expected set size. It does not require any individual draw to retain 95% of the grid.

Each of the 2,404 stored alternatives satisfies its assigned difference and bias bounds. The calculation checks each distance with a separate extended-precision reconstruction of the physical mean. A feasible alternative suffices; optimizing further can only strengthen a given term. Claude Code (Pro Mac, first-party OAuth, claude-opus-5-5) independently checked the likelihood-ratio direction and counting. Its suggestion that an exact optimizer was required was too strong. No independent mock or survey amplitude entered this test.

[Frozen protocol](protocol.md) · [Evaluator](evaluate.py) · [Witnesses](witnesses.csv) · [Numerical results](results.json).
