# A shell-robust allocation for DESI radial draws

A frozen 39-QSO/25-LRG split reduced estimated conditional Monte Carlo error
by **6.2% to 8.0%** across nine shells on one released DESI development mock.
It passed both prespecified point-estimate criteria on a disjoint seed bank.
The paired sensitivity analysis was less decisive. Keep 32/32 as the reference
when testing transfer to new skies.

![Allocation selected from the previous bank and fresh standard-error ratios with resampling bands](radial-minimax.png)

| Quantity | Result |
| --- | ---: |
| First-shell SE, 32 QSO / 32 LRG | 5.924 points |
| First-shell SE, 39 QSO / 25 LRG | 5.554 points |
| First-shell SE ratio, target ≤0.95 | 0.938 |
| Maximum over nine shell SE ratios, target ≤1.05 | 0.938 |
| Summed paint time, 32/32 vs 39/25 | 87.01 vs 80.20 s |
| Whole crossed-bank execution | 115.57 s, one local CPU rank |

The first shell is at 0.00315959 h/Mpc. Units are percentage points of
the fixed native peak. The first-shell contrast mean changed by +0.080 points.
The 7.8% paint-time reduction compares subsets of the same run. It excludes
catalogue intake, baselines and pair cross-products. Peak RSS was 2.60 GB.

## Design and sensitivity

The pilot enumerated allocations from 32/32 to 56/8 at a total of 64 vectors.
It minimized the largest predicted SE ratio across the nine shells. It estimated
signed QSO, LRG and interaction components from the earlier full crossed array.
Predicted variance at allocation n/m was A/n + B/m + C/(nm). Every candidate
had positive predicted variance in every shell. The pilot predicted 0.906 in
the first shell and a maximum ratio of 0.976 for the selected 39/25 split.

Each comparison uses common prefixes from a 39-by-32 crossed bank, so the
nine ratios and two allocations share draws. We independently resampled the
two tracer axes and carried the same resamples into both allocations and all
shells. In 4,096 resamples with fixed prefix strata, **52.9%** met both
point-estimate criteria. The 95th percentile of the greatest ratio was
**1.099**. With exchangeable prefix assignment from each full tracer pool,
**64.8%** met both and the corresponding percentile was **1.103**. These are
exploratory resampling diagnostics. The median maximum and exceedance rates
depend on the resampling choice. [Owen and Eckles on crossed arrays](https://arxiv.org/abs/1106.2125)

## Scope and reproduction

The test holds one public sky, random index, masks, weights, normalization
and radial curves fixed. It checks transfer across Monte Carlo seeds.
The result does not measure mock-to-mock scatter, survey covariance, a
radial-integral-constraint correction or a primordial non-Gaussianity
constraint. The Air-held validation sample was outside this test.
[DESI DR1 cross-power analysis](https://arxiv.org/html/2604.05213v1#S3.SS3)

The public [design bank](https://github.com/houstongolden/bigbounce/tree/cbe6f283769dc326fc9fc3c1e3a07ef608bc6c5c/research/desi-radial-allocation-20261206)
pins the inputs and reusable painter. The runner extracts the exact source
and historical packets. The independent verifier checked 18 allocation-shell
computations by distinct two-by-two differences, native and bilinear closure,
and all 71 fresh seed fingerprints against earlier banks. No RunPod ran.

```sh
bash run.sh BIGBOUNCE_REPO CATALOG_DIR LRG_MANIFEST MPI_VENV MPI_LIBRARY_DIR result.json
# Replace INPUT_DIR with the result.inputs.* directory printed by the shell glob.
python reduce.py INPUT_DIR/design-result.json result.json summary.json
python verify.py result.json summary.json INPUT_DIR/design-result.json INPUT_DIR/pilot-result.json INPUT_DIR/radial/result.json
python sensitivity.py result.json sensitivity.json
python plot.py summary.json sensitivity.json radial-minimax.png
```

[Protocol](protocol.md) · [Independent checks](reviews.md) · [Fresh data](result.json) · [Reduction](summary.json) · [Sensitivity](sensitivity.json)
