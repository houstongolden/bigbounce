# Sharing the variance fit improved the synthetic DESI decision

Two preregistered local experiments compared the 48 QSO / 24 LRG and 32 QSO / 32 LRG allocations in twelve types of crossed synthetic banks with known variance. Each experiment used 196,608 banks. Both used the same simulated allocations and thresholds as the earlier public-mock study. Their purpose was to test the decision rule against known truth.

In the first experiment, fitting both allocations from one complete bank reduced wrong calls at every case and cutoff among replicates where both methods were valid. Counting invalid estimates as failures also favored the shared fit in all 24 comparisons. The common fit still returned invalid estimates in 5.5% of Gaussian and 6.2% of Student t₅ banks in the cases with a 60% interaction contribution.

The follow-up changed the seed and isolated how many cells each fit used. Fitting shared moments from just the 32×32 reference bank reduced wrong or invalid calls in **24 of 24** comparisons with the separate-prefix method. The corresponding 48×24 challenger-only fit improved **23 of 24** comparisons. At true ratio 1.02 and cutoff 1.05 in the Gaussian case, failure was **46.64%** for separate fits, **36.35%** for the reference-only shared fit, **47.53%** for the challenger-only shared fit and **38.82%** for the complete-bank shared fit. The reference-only shared fit also beat the larger shared fit at that cutoff.

![Wrong or invalid decisions by known ratio, estimator and cutoff](synthetic-gate-calibration.png)

The reference-only arm uses 1,024 cells. The challenger-only arm uses 1,152 cells. The separate fits require 1,408 distinct cells across the overlapping prefixes. The complete bank uses 1,536 cells. These are cell counts, with no measured real-painter time comparison. In the Gaussian high-interaction case, the best of the four fits still failed about 42% at the 0.95 cutoff. The cases are scalar and narrowly specified. They do not supply an operating rate for nine real DESI shells or a rule for overturning the public-mock stop.

The first experiment matched the previously derived exact Gaussian benchmarks within five binomial standard errors. Both runs reproduced JSON byte for byte. An independent numerical reduction of the first experiment matched 48 estimator and cutoff decision tables and 24 paired tables exactly. Its largest discrepancy in log-ratio RMSE was below 2.0 × 10⁻¹⁴. Codex/Astra independently reviewed the crossed variance identity and the common-valid denominator. Each main compute pass took under five seconds of elapsed local time on the Pro. No RunPod or independent DESI mock access was used.

The prospective holdout comparison should preserve 32/32 and use independent sets of repeat paints as the empirical variance reference. Nested and shared fits should use separate preregistered analysis rules. Measure errors at both thresholds, invalid rates and the actual painting cost. These simulations favor evaluating the reference-only shared fit in that comparison. Deployment and cross-mock generalization remain open.

[Initial protocol](PROTOCOL.md) · [Initial results](result.json) · [Footprint control](footprint-control/PROTOCOL.md) · [Footprint results](footprint-control/result.json) · [Independent reduction](independent-reduction/receipt.json)
