# The southern DESI placement response survives single-mode-pair deletion

The southern low-latitude cross-power response is distributed across the
registered Fourier shell in this public development mock. Removing any
one of its 1,877 conjugate pairs preserved the sign and at least **99.79%**
of the full response. The three largest absolute pair contributions
account for **0.75%** of the sum of absolute contributions.

| Southern DESI shell | Conjugate pairs | Full response | Range after removing one pair | Largest three absolute contributions |
| --- | ---: | ---: | ---: | ---: |
| Low latitude, k = 0.007090285 | 1,877 | −18.12730 | −18.13769 to −18.09012 | 0.75% |
| High latitude, k = 0.005082926 | 925 | +8.32324 | +8.25095 to +8.33307 | 2.85% |

The wavenumbers are in h/Mpc. Responses are in percentage points of the
fixed native regional peak. For the primary low-latitude shell, the
two-or-more-tile groups contributed **76.75% to 76.82%** of the signed
remaining response over all single-pair deletions.

## Removing several pairs

The exploratory curve shows the smallest possible signed response after
removing a fixed number of pairs. For each count, remove the contributions
most aligned with the sign of the full result. Recompute the remaining
shell mean with its reduced mode count. The first worst-case deletion
below half of the full amplitude takes **588 of 1,877 pairs (31.3%)** on the
primary shell and **89 of 925 (9.6%)** on the contextual high-latitude shell.
This curve deliberately picks the most influential subset from the observed
mock. It does not estimate what a specific instrument or mask would remove.

![Worst-case retained signed response as more conjugate Fourier mode pairs are removed, with half-amplitude crossings at 31.3% and 9.6%](desi-qso-mode-leverage.png)

## What the check establishes

The comparison uses the published eight paired placements from public
DESI DR1 dark EZmock mock1, random index zero, on the same 96³ mesh.
It checks leverage of modes in the windowed LRG–QSO cross-power contrast.
The survey window correlates neighboring Fourier modes. This experiment
gives no independent realization count, survey-confidence interval or
radial-integral-constraint correction. Those require the same-release
independent radial selection and paired covariance design. [Parent tile attribution](https://github.com/Hubify-Projects/bigbounce/tree/7d06750d2312fbe4b6bb79132fc906a118ba46da/research/desi-qso-tile-attribution-20261206) · [DESI DR1 mock release](https://data.desi.lbl.gov/doc/releases/dr1/#lss-mock-catalogs) · [DESI cross-power calibration](https://arxiv.org/html/2604.05213v1#S3.SS3)

## Reproduce

```sh
shasum -a 256 -c preflight.sha256
bash run.sh BIGBOUNCE_GIT MOCK1_CATALOGS LRG_MANIFEST MPI_VENV MPI_LIB replay.json
cmp result.json replay.json
python reduce.py replay.json summary-replay.json
cmp summary.json summary-replay.json
python3 verify.py replay.json summary-replay.json TILE_PARENT_RESULT verification-replay.json
cmp verification.json verification-replay.json
python plot.py summary.json desi-qso-mode-leverage.png
```

The inputs and software environment are the same as those documented in
the parent tile result. The verifier independently compares 96 archived
draw/target/tile sums, 2,802 individual deletions and 2,802 fixed-count
extrema. The real-input run and replay use the Pro CPU. Air retains custody
of the held-out inputs.

An independent Codex/Astra review, Claude Code Sonnet 5.5 and Grok Bot
cross-checked the method. Grok's serving model was undisclosed. Claude
correctly derived the normalization but called conjugate pairs independent
units. They are counting units for the deletion experiment, and the
windowed modes can be correlated. Native Antigravity exposed no model
selector or composer for a review.
