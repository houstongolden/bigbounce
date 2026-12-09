# A sharper DESI equivalence test still needs more than 499 pairs

If two frozen procedures have equal rejection rates and disagree on 5% of independent mock pairs, the sharper test gives a **1.62%** chance of certifying a difference smaller than two percentage points at 499 pairs. At 1,000 pairs that rises to **61.34%**, and at 2,000 to **96.72%**. With a true half-point difference at the same discordance, the 2,000-pair probability is **87.27%**. The 499-pair reserve still serves its original rank-test purpose. This result supplies a separate planning benchmark for an equivalence audit. [Previous confidence-band calculation](../RESULTS.md)

![Exact paired equivalence planning probabilities by sample size for two margins](paired-equivalence-envelope.png)

| Independent matched pairs | Certify within 1 point, equal rates | Certify within 2 points, equal rates | Certify within 2 points, half-point true difference |
| ---: | ---: | ---: | ---: |
| 499 | 0.0000058% | 1.62% | 1.50% |
| 1,000 | 0.0000015% | 61.34% | 50.99% |
| 2,000 | 5.71% | 96.72% | 87.27% |
| 4,000 | 67.62% | 99.99% | 99.20% |
| 8,000 | 97.03% | 100.00% | 100.00% |

All cells assume 5% discordance. These are exact design probabilities computed from the paired multinomial law under the stated assumptions. The grid of cutoffs and the discreteness of matched counts can cause local dips. The bound certifies closeness of marginal rejection rates. The two procedures can still disagree on individual mocks.

## Global null check

For one component null, conditional rejection is a lower-tail event in the number of new-only discordances. At fixed discordance probability, its null probability is greatest on the margin boundary. A partition of possible discordance probabilities then bounds each summand by a binomial mass at its interval maximum times the conditional lower tail at the right endpoint. The mirror test covers the other margin, and equivalence requires rejecting both. The intersection–union argument controls the probability of falsely certifying equivalence regardless of dependence between the two tests. Exact unconditional tests for matched binary data are established. The new work applies this calibration check to the proposed DESI audit. [Matched-pair noninferiority and equivalence](https://doi.org/10.1111/j.0006-341X.2001.00478.x)

The tested thresholds have numerical upper envelopes between 4.49% and 4.90% on the complete feasible nuisance domain. The 0.049 cutoff leaves a buffer below 5% for numerical calculations. The interval bound is mathematical, with SciPy floating point used to evaluate its terms. A 4,001-point scan per selected rule checked the bound independently. Checking the exact integer score inequality compared all 125,250 possible count pairs for each 499-pair margin. The [buffer check](buffer-check.json) found identical selected cutoffs at the 0.049 and 0.05 calibration ceilings for 499, 1,000, and 2,000 pairs. The Pro completed the primary table in 71 seconds. Codex/Astra independently checked the one-sided monotonicity, interval bound, and intersection–union conclusion.

Use the [frozen protocol](PROTOCOL.md) and the preceding [scenario inputs](../result.json). No catalogue, observed contrast, actual discordance estimate, or reserved mock identity entered the calculation. This covers one declared audit cell and margin for fixed rules. It provides no decision about funding additional mocks and no evidence about the true sky.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python envelope.py > replay.json
cmp result.json replay.json
python buffer_check.py > buffer-check-replay.json
cmp buffer-check.json buffer-check-replay.json
python plot.py
```

[Directed-rounding verification for the six cutoffs through 2,000 pairs](ROUNDING-AUDIT.md)

## Independent replay of planning probabilities

A separate Python standard-library calculation built the acceptance interval from the exact integer rule and summed the multinomial probabilities directly. It reproduced all 80 archived scenarios at 499, 1,000, 2,000, 4,000 and 8,000 pairs. The largest absolute probability difference was (2.91 \times 10^{-12}) when rounded upward. This checks the alternative-side probabilities independently of the SciPy conditional CDF subtraction. The directed-rounding audit above addresses null size.

```sh
python3 direct_power_check.py result.json > direct-power-replay.json
```

The [replay receipt](direct-power-check.json) records the scenario count and maximum differences. No mock data entered the calculation.
