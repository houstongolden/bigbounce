# What 499 matched DESI mocks can say about two decision rules

At **5% assumed discordance**, 499 independent mock pairs give **57.9% power** to detect a real two-percentage-point increase in rejection rate with a one-sided exact McNemar test. If the rules have equal rejection rates, those same 499 pairs have a **0.0000082%** chance of certifying a difference smaller than two points using the prespecified conservative confidence band. The design decision is to reserve the existing sample for its prespecified rank-test purpose and treat method equivalence as a separate objective with its own margin and sample budget. [Protocol fixed before evaluation](PROTOCOL.md)

![DESI design curves for detecting an increase and certifying a small difference](paired-decision-precision.png)

## Planning scenario with 5% discordance

The two certification columns assume equal rejection rates. The final column assumes the new rule raises the rejection rate by two percentage points. These scenarios use the same paired marginalization and different decision rules.

| Matched pairs | Certify difference below 1 point | Certify difference below 2 points | Detect a true 2-point increase |
| ---: | ---: | ---: | ---: |
| 499 | 7.66 × 10⁻¹⁰% | 0.0000082% | 57.86% |
| 1,000 | 7.66 × 10⁻¹⁶% | 0.70% | 86.54% |
| 2,000 | 2.66 × 10⁻¹¹% | 71.08% | 99.03% |
| 4,000 | 14.75% | 99.36% | 100.00% |
| 8,000 | 82.90% | 100.00% | 100.00% |

The confidence-based certification is intentionally conservative. Even at 1% true discordance its chance of certifying the one-point margin with 499 pairs is only 0.66%. At that sample size the one-point margin passes exactly when all decisions agree. The upper bound on discordance in that case is 0.737 points. A two-point equivalence certificate is possible with up to three disagreements or with exactly four disagreements evenly split between procedures. Integer thresholds make exact probabilities step with sample size. The first and last columns contain rounded values. The [full numerical receipt](result.json) includes all discordance settings and a half-point true difference inside each equivalence margin.

## Estimand and verification

Count disagreements within each mock pair. Given discordance count D, the count where only the new procedure rejects is binomial with parameter θ. The signed change in marginal rejection rate is q(2θ−1), where q is the discordance probability. A one-sided 97.5% exact upper interval for q and a two-sided 97.5% exact interval for θ give at least 95% coverage of the projected band by the union bound. The directional test conditions on D and rejects for sufficiently many new-only decisions under θ=0.5. Its realized size in the 499-pair, 5%-discordance scenario is 3.38%. Pairing helps when the two procedures frequently agree. Equal marginal rates can still coexist with substantial per-mock disagreement. [Prior single-threshold planning](https://github.com/houstongolden/bigbounce/blob/8f3321b568/research/stewards_validation/desi/calibration/finite-holdout.md) · [Paired proportion intervals](https://www.site.uottawa.ca/~nat/Courses/csi5388/Newcombe.1998.pdf#page=1)

On the Pro, the direct beta-interval implementation agreed with the binomial inversion for all 125,250 possible count pairs at each margin. An exact integer multinomial sum and 200,000 seeded draws separately checked each illustrated 1%-discordance probability. The JSON replay matched byte for byte. Codex/Astra independently derived the conditional acceptance rule, and Claude Code on signed-in OAuth identified the discrete jumps and the distinction between marginal rates and agreement. The analysis used no DESI catalogue, reserved identity, or sky measurement. No RunPod compute was used.

The results apply to one predetermined cell, two frozen rules, and independently sampled pairs. They do not estimate the actual discordance, account for rules trained on the evaluation bank, or establish false-positive control across the nuisance grid. More efficient exact paired equivalence tests may improve on this confidence construction. Freeze the intended observable and tolerance before seeing the held-out decisions.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python plan.py > replay.json
cmp result.json replay.json
python plot.py
```

[Follow-up using a globally calibrated exact test](nuisance-envelope/RESULTS.md)
