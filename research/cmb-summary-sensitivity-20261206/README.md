# How sensitive is the BigBounce birefringence benchmark?

This audit asks how much the archived BigBounce Planck–ACT benchmark depends on foreground treatment, cross-experiment covariance and a shared polarization-angle offset. It uses seven published Planck PR4 summary choices separately with one fixed ACT DR6 summary. The curves describe specified Gaussian scenarios. The data used here cannot identify either the additional covariance or the shared offset. [Planck PR4, Table 1 and text](https://arxiv.org/html/2201.07682v2) · [ACT DR6, Table 3](https://arxiv.org/html/2509.13654v2)

![Seven Planck treatments against the fixed ACT result under three error scenarios](cmb-summary-sensitivity.png)

| Summary scenario | Standardized margin above zero |
| --- | ---: |
| Archived Planck treatment, independent errors and zero added offset | 3.93σ |
| Archived treatment, cross-experiment correlation 0.50 and zero added offset | 3.25σ |
| Archived treatment, correlation 0.50 and shared offset bounded by 0.05° | 2.58σ |
| Planck without 353 GHz, independent errors and zero added offset | 2.87σ |
| Planck with the 93% sky filament treatment, independent errors and zero added offset | 4.24σ |

The original combination is 0.24148° ± 0.06140°. With correlation bounded above by 0.50, the archived weights require the absolute additional shared angle offset to be at most **0.01868°** to retain a 3σ margin. This is a calibration requirement conditional on the summary model and the chosen correlation bound. It is sensitive to which Planck treatment supplies the mean and marginal error.

## Coverage and identifiability

Let the weighted summary have mean β + b and standard deviation s. The weights are held fixed across correlations. The familiar interval expands each side of the normal interval by the bound B on |b|. The shortest symmetric interval centered on the weighted summary uses the half-width h that gives 95% coverage at b = B and the largest allowed s. For positive h, coverage decreases with |b|. At the solution h > B, coverage also decreases with s, so that endpoint controls uniform coverage. With correlation in [0, 0.50] and B = 0.05°, the archived weights give **[0.06835°, 0.41461°]** by exact Gaussian inversion, compared with [0.04592°, 0.43705°] from the expanded-normal interval. Both are conditional confidence intervals in the summary model.

An unrestricted common b absorbs any fixed β in the summary likelihood. Profiling then gives the same likelihood for every β. A near-singular reweighted GLS example in the archive shows that the independent-error number is an upper margin only for the frozen statistic with nonnegative correlation and zero added offset. Correlation 0.9999 in the example is mathematical only.

## What changes in the paper

Use the published joint map analysis as the leading observational comparison. Eskilt reports 0.277° ± 0.057° using ACT–Planck cross-spectra and the reported instrument priors, with 4.8σ nominal significance and 3.5σ under its dust mitigation test. Those results use shared Planck and ACT inputs, so any comparison with the earlier summaries must account for overlap. Relative detector calibration provides an additional check on the foreground-assisted inference, while absolute calibration or a foreground model is required for the common mode. [Eskilt joint ACT–Planck analysis](https://arxiv.org/abs/2608.06480) · [Lonappan et al. differential calibration](https://arxiv.org/abs/2609.09149)

For the archived P1C pipeline and unified-paper discussion, label 3.93σ as the diagonal summary diagnostic from preliminary assumptions, with the sensitivity grid linked. The current P1a draft already labels 0.342° as the WMAP–Planck result. For its next coordinated observational revision, add the joint ACT–Planck reference and tie the spectator-ALP test to the model's predictive distribution. A fixed 0.27° benchmark compared with zero rotation cannot discriminate bounce from other mechanisms that also predict similar angles. A discriminating test needs predeclared predictions for an additional observable, with a joint likelihood that includes calibration and foreground uncertainty.

## Reproduce

```sh
shasum -a 256 -c preflight.sha256
python3 calculate.py inputs.json replay.json
cmp result.json replay.json
python3 verify.py inputs.json replay.json legacy-summary.json replay-verification.json
cmp verification.json replay-verification.json
```

The separate verifier checks the archived numerical result, 84 sensitivity records and 1,260 coverage evaluations per interval method. The two scripts use the Python standard library. Rebuild the chart with `python3 plot.py` in an environment with Matplotlib and NumPy.

## Review provenance

Codex ran the calculation on the MacBook Pro. An independent Codex/Astra derivation checked the variance and 3σ threshold. A targeted Claude Code review on the Pro reported Sonnet 5.5 and independently checked the expanded-normal interval and common-offset degeneracy. Grok Bot on the Pro independently derived those results and suggested exact coverage inversion. Its serving model was undisclosed. The review responses predate the new numerical inversion and the separate verifier checks that addition. Signed-in Antigravity returned no usable review. The paper and live lab sites were outside this archive change.

## Can a different weighting restore the 3σ margin?

An extension allows any real Planck weight `w` and ACT weight `1-w`,
including negative weights. A single weight must work across all seven
alternative Planck summaries. The benchmark uses the smallest one-sided
Gaussian summary margin over the foreground choices, an error correlation
between zero and a specified ceiling, and an added shared offset bounded
in absolute value. The alternatives reuse Planck data and enter one at a
time. The optimization uses the published means and standard errors as
inputs, so its output is a sensitivity bound for these inputs.

| Correlation range | Absolute offset bound | Best worst-case margin | Planck weight |
| --- | ---: | ---: | ---: |
| 0 only | 0° | 2.93027σ | 0.04416 |
| 0 to 0.50 | 0° | 2.90541σ | 0 |
| 0 only | 0.05° | 2.23430σ | 0.02208 |
| 0 to 0.50 | 0.05° | 2.22973σ | 0 |

![Certified upper margins across correlation ceilings, with and without a shared calibration offset](weight-bound.png)

An upper certificate uses the no-353 GHz Planck alternative. At adverse
offset `B`, let `p=(0.08-B)/0.21` and `a=(0.215-B)/0.074`. With correlation
`r`, Cauchy–Schwarz in the covariance inner product bounds the standardized
margin of every affine weight by `sqrt(a² + (p-r*a)²/(1-r²))`. The tightest
certificate in the allowed range takes `r=min(rho_ceiling,p/a)`. For
`rho_ceiling >= p/a` the certificate equals ACT alone. The switch occurs at
0.13112 for zero offset and 0.06407 for the 0.05° bound. Below the switch,
the covariance-inverse mean direction supplies a nonnegative Planck weight.
The no-353 alternative controls continuously. All other Planck means are
higher and all but the 63% filament fit have equal or smaller standard errors.
For that fit the weighted mean rises by `0.21w` and the weighted standard
error rises by at most `0.07w` by the triangle inequality. Even at the largest
certified margin, `2.930274 × 0.07w < 0.21w` for positive `w`.
The independent verifier checks this dominance condition and all 102 sampled
certificates and common-weight witnesses.

The 3σ summary benchmark therefore depends on which foreground treatment is
accepted. Even zero added offset and independent summary errors leave the
best worst-case diagnostic below 3σ. The joint map analysis uses cross-spectra
and instrument priors beyond these two marginal summaries. This bound does
not limit the map analysis or assign a calibrated p-value to data-selected
weights. [Planck PR4, Section V](https://arxiv.org/html/2201.07682v2#S5) ·
[ACT DR6, Table 3](https://arxiv.org/html/2509.13654v2#S5) ·
[Joint ACT–Planck analysis](https://arxiv.org/abs/2608.06480)

    python3 weight-bound.py inputs.json weight-bound.replay.json
    cmp weight-bound.json weight-bound.replay.json
    python3 verify-weight-bound.py

Codex implemented and replayed the extension on the MacBook Pro. Codex/Astra
independently derived the covariance certificate and the four endpoint
bounds. The earlier Claude Code and Grok Bot reviews apply to the underlying
summary assumptions and shared-offset degeneracy.
