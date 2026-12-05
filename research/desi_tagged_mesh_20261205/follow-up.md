# Independent southern low-latitude confirmation

In the prespecified 0.018–0.020 h Mpc⁻¹ bin of the southern low-latitude selection, the independent 128-draw sample estimated a signed QSO-first minus LRG-first quadrupole difference of **−0.0108% of the native peak**. The Monte Carlo standard error was **0.0081 percentage points**, below the planned 0.01-point precision. The approximate one-cell 95% sampling interval was **[−0.0268%, +0.0051%]**. The original 16 draws in this bin had estimated −0.0429% with a standard error of 0.0204 points. The repeat gives weaker evidence for a signed effect. The interval covers the sampling of fixed development-mock pairs. Survey variance and the other regions are outside that interval.

## Why use direct sampling for the confirmation?

A planning run applied 32 independent common-sign probes to all **129,007** tagged pairs in the same southern region. It took 39.10 seconds on the Pro and gave a worst-bin standard error of 0.0411 percentage points for the paired order difference. The measured variance suggests roughly **542** sign probes would be needed for a worst-bin one-standard-error target of 0.01 points in that region if the variance stayed at its pilot estimate. Paired subtraction reduces the standard error relative to estimating either order separately. The independent direct 128-draw confirmation took 116.29 seconds and met that target at its prespecified bin. The two precision comparisons concern different scopes, namely the worst sign-probe bin and the primary direct-sampling bin.

The signed full-list pilot quantifies computational trade-offs in one region and one public development realization. It supplies no empirical matched-mock covariance. DESI’s reserved realization identities remained unopened. [Signed probe protocol](signed-variance-protocol.md) · [Signed probe counts and variances](signed-variance.json)

## Replay

Use the same pinned software, catalogue files and normalization receipt as [the original mesh diagnostic](README.md#replay). The [confirmation protocol](sgc-confirmation-protocol.md), [all nine bins](sgc-confirmation.json) and [primary-bin calculation](sgc-primary.json) record the inputs and answer.

```sh
python measure_mesh.py "$CATALOG" \
  "$DESI_SOURCE/cross-tracer-intake/mock1-lrg-official.json" \
  "$DESI_SOURCE/cross-tracer-intake/lrg-qso-native-results.json" \
  sgc-confirmation.json --region SGC_low --sample 128 --seed 2026120505
python signed_variance.py "$CATALOG" \
  "$DESI_SOURCE/cross-tracer-intake/mock1-lrg-official.json" \
  "$DESI_SOURCE/cross-tracer-intake/lrg-qso-native-results.json" signed-variance.json
python summarize-confirmation.py
```

A [paired grid-resolution check](mesh-resolution.md) repeats the same 128 draws at 128³ and compares the result against 96³.
