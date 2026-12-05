# A reusable threshold costs sensitivity in the DESI sign benchmark

![Correct sign calls from ordinary and reusable cutoffs at six paired injection settings](reusable-sign.png)

We calibrated two directional tests on 499 fresh Gaussian development draws and evaluated each on the same 768 new draws per case. The score, four mock-1 windows, synthetic covariance and treatment of fit failures were held fixed. Three nuisance settings crossed with zero and ±40 contrast gave six calibration nulls for each direction. This includes both a vanishing latitude difference and an opposite-sign injection among the null cases for each directional call.

| Nonzero contrast endpoint | Correct, ordinary → reusable | Wrong, ordinary → reusable | Correct calls lost, percentage points (95% interval) |
| --- | ---: | ---: | ---: |
| Nominal, −40 | 61 → 39 | 20 → 7 | 2.86 (1.80–4.31) |
| Nominal, +40 | 61 → 27 | 24 → 13 | 4.43 (3.09–6.13) |
| Lower low-latitude bias, −40 | 71 → 39 | 27 → 10 | 4.17 (2.87–5.83) |
| Lower low-latitude bias, +40 | 34 → 18 | 41 → 22 | 2.08 (1.20–3.36) |
| Higher low-latitude bias, −40 | 66 → 40 | 11 → 3 | 3.39 (2.22–4.92) |
| Higher low-latitude bias, +40 | 61 → 28 | 21 → 10 | 4.30 (2.98–5.98) |

Correct calls fell from **354 to 191** across 4,608 aligned nonzero cases. Wrong calls fell from 144 to 65. These totals are descriptive because evaluation draws are shared across settings. The confidence intervals are per case and conditional on the calibrated thresholds. In one nuisance corner with +40 injected, even the stricter rule returned more wrong than correct calls (22 vs 18). A low probability of a wrong call under a given null does not give a low probability of error among the signals that pass a threshold. We recorded 10 failed fits among the 4,491 calibration fits and 25 among the 6,912 evaluation fits. Failed fits supplied zero threshold evidence and no decision.

## Which guarantee each cutoff buys

The ordinary rule uses rank 25 and takes the largest threshold across the six null cases in each direction. The fitted scores in this run yielded cutoffs of 1.607 for negative calls and 1.705 for positive calls. Under the specified null cases, exchangeability bounds a new directional false positive by 5% over calibration and evaluation draws. [Finite-sample treatment of simulated tests with nuisance parameters](https://jeanmariedufour.research.mcgill.ca/Dufour_2006_JE_MCT.pdf)

For a cutoff to be reused, the 13th-highest score is the largest admissible rank under the prespecified union bound. At each null case the chance that fitted-threshold size exceeds 5% is at most 0.2686%. The next rank gives 0.5656%, above the per-case budget of 0.4167%. Across all twelve direction-case pairs, the failure bound is 3.2228%. Taking the maximum threshold within each direction makes rejection more conservative. For a null distribution with atoms, use its lower 95th percentile q. Strict rejection above q has size at most 5%, while a calibration draw reaches or exceeds q with probability at least 5%. A bad threshold therefore implies too few such draws, bounded by the same binomial lower tail. Shared draws across cells do not affect this bound.

The rank-13 cutoffs were 1.918 and 2.100. At zero contrast, conditional size control of 5% *per direction* allows up to 10% for either direction on good calibration sets. Separate rank control implies a 5.2% marginal bound for either direction with the stricter cutoff. The result leaves formal two-sided size, interpolation between null settings and performance under real DESI systematics open. The safe conclusion is about the specified synthetic benchmark. Raising the cutoff cost sensitivity even at the nominal setting, so a reusable threshold belongs with an explicit error requirement and a separate power gate.

Codex ran the experiment on the Pro CPU. The signed-in Grok Bot chat displayed as `[pro] BigBounce science reviewer` independently recovered ranks 13 and 14 and the union-bound argument without seeing the output. The underlying model was undisclosed. The signed-in Antigravity picker showed Gemini 4 Neon unavailable on the subscription and Gemini 4 Hydrogen Extra High blocked by quota until December 10 at 5:47 p.m. Pacific. No paid run or reserved catalog was opened.

[Prespecified protocol](reusable-sign-protocol.md) · [Full receipt](reusable-sign-results.json) · [Simulation](reusable_sign.py) · [Figure source](plot_reusable_sign.py)
