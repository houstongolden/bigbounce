# Which tracer drives the DESI radial-control shift and its numerical error?

On one released SGC high-latitude mock, the LRG radial curve dominates the
mean shift, while QSO draws dominate the estimated finite-draw variance.
At the preselected shell, k = 0.00315959 h/Mpc, the observed counts curve
minus the approximate FKP curve shifts the raw cross-monopole by
**−229.96 ± 6.29 percentage points of the native regional peak**. The error
is a conditional Monte Carlo standard error from crossed variance
components. The independent-axis bootstrap gives 6.06 points.

![Crossed radial contrasts, including the mean attribution at the selected shell](crossed-radial.png)

| Contribution at the selected shell | Mean shift in percentage points |
| --- | ---: |
| QSO-only | −1.42 |
| LRG-only | −197.50 |
| Interaction | −31.05 |
| Total | −229.96 |

The QSO draw component accounts for 99.97% of the estimated variance of
the total mean at the selected shell. The original eight paired draws give
−235.37 points. The sixteen diagonals alone give −229.96 points, within
0.006 points of the full crossed estimate. The two disjoint eight-by-eight
blocks give −235.38 and −224.54 points. At this shell and under these fixed
curves, more QSO radial draws would address the dominant numerical error
before expansion of the LRG draws. All nine shell results are archived.

## Scope and replay

The 256 combinations reuse the same sixteen QSO and sixteen LRG draws.
The sky, galaxy data, weights, alpha, mesh and survey realization are fixed.
The counts minus FKP comparison is a stress test of the adopted radial
marginal. The matched survey random construction and independent mock phases
are still required to estimate the radial integral constraint or joint
covariance. [DESI cross-power method](https://arxiv.org/html/2604.05213v1#S3.SS3)

Two Pro CPU executions reproduced every measured pairing and input fingerprint.
The exact replay matched the published first eight diagonals and the native
spectrum, with a maximum direct closure residual of 1.26e-14 of the peak over
both arms. A separate standard-library reduction recomputed all 36
term-shell means and variance components using differences over distinct
two-by-two pairs. Exact replay took 62.55 seconds and 1.75 GB peak RSS. Both
executions used one rank and no RunPod.

The runner pins the public catalogue and calculation lineage. Use the released
mock1 catalogue directory and LRG manifest described in the
[paired mesh packet](../desi-placement-mesh-20261206/README.md).

```sh
bash run.sh BIGBOUNCE_REPO CATALOG_DIR MOCK1_LRG_MANIFEST MPI_VENV MPI_LIBRARY_DIR result.json
python reduce.py result.json summary.json
python verify.py result.json summary.json verification.json
python plot.py summary.json crossed-radial.png
```

[Protocol](protocol.md) · [Independent review](reviews.md) · [Raw results](result.json) · [Summary](summary.json)
