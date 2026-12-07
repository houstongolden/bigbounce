# DESI radial draws at the same painting-time budget

A frozen **48-QSO/24-LRG** split improved the point estimate of Monte Carlo
standard error in all nine shells on both high-latitude footprints of public
DESI DR1 EZmock 1. Summed painting time was within budget in both footprints.
The northern first shell improved by **4.91%**, just short of the frozen
**5%** requirement. The joint decision is to keep **32/32** as the reference
for independent-mock validation.

![First-shell and all-shell error ratios plus measured painting cost on the north and south footprints](matched-budget.png)

| Footprint | First-shell SE ratio, target ≤0.95 | Greatest shell SE ratio, ceiling 1.05 | Balanced → chosen painting time |
| --- | ---: | ---: | ---: |
| North Galactic Cap | **0.95085** | 0.96447 | 135.91 → 133.60 s |
| South Galactic Cap | **0.81135** | 0.85459 | 86.97 → 86.15 s |

The southern first-shell improvement was **18.86%**. The northern miss
was **0.085 percentage points** of improvement. The first shell is at
0.00315959 h/Mpc. Painting time includes both radial-treatment paints for
each random draw and excludes catalog intake, setup and pair cross-products.
These are paired sums within each crossed bank. They do not establish
end-to-end speedup. The runs took 190.06 s north and 123.05 s south on one
local CPU rank each.

## Selection and uncertainty

Among 143 allocations meeting the predicted cost and all-shell limits, the
archived banks selected 48/24. It sat at the upper QSO limit of the searched
grid. The design predicted a worst-footprint first-shell ratio of 0.81659
and a highest relative painting time of 0.99144. The fresh northern
measurement was substantially less favorable than that fitted prediction.

The two tracer axes were resampled independently within each fixed
footprint with shared draw indices across the nested allocations and all
shells. The share of resamples passing both error thresholds was **35.5%**
with fixed prefix strata and **80.0%** with exchangeable prefix assignment.
The 95th percentile of the greatest shell ratio was **1.221** and **1.096**,
respectively. These are diagnostics for 4,096 resamples per scheme, with
4,096 valid draws in each. They are sensitive to what is resampled and do
not supply a calibrated joint confidence bound.
[Crossed-array resampling](https://arxiv.org/abs/1106.2125)

Both footprints informed selection and belong to a single public mock.
Fresh independent random-number draws evaluate conditional painting error
for those two fixed skies. They do not measure transfer across cosmological
realizations, survey covariance or a change in primordial non-Gaussianity
constraints. The reserved mocks stayed sealed. [DESI DR1 mock
catalogs](https://data.desi.lbl.gov/doc/releases/dr1/#lss-mock-catalogs) ·
[DESI cross-power methods](https://arxiv.org/html/2604.05213v1#S3.SS3)

## Verification

All 160 fresh draw fingerprints were distinct from each other and from
the pinned archived development draws. The native spectrum recovered
exactly in both footprints. Bilinear closure was within 8.77 × 10⁻¹⁵ of the
native spectral peak. A separate squared two-by-two contrast calculation
recovered all 36 allocation-shell interaction terms. The reduction
replayed byte-for-byte.

Codex/Astra independently checked the selection rule and identified the
boundary winner. Signed-in Claude Code Sonnet 5.5 reviewed the method
before fresh results and distinguished the conditional estimand, the
two bootstrap schemes and measured painting cost. The local calculations
used one MPI rank on the Pro, with Open MPI 5.0.11. No RunPod was used.

## Reproduction

Use the public EZmock 1 catalog files and the LRG manifest from the
[earlier custody packet](https://github.com/houstongolden/bigbounce/tree/32aa3838ddaf7bcce1ec929285ff57698a054096/research/desi-radial-ngc-transfer-20261206).
Make the pinned archive branches available to the local BigBounce Git
checkout. The replay reproduces the selection and reruns the public painter.
Timing fields can change. To replay the reduction alone, use the included
fresh draw arrays.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python reduction.py result-NGC.json result-SGC.json design.json > replay.json
cmp summary.json replay.json
python plot.py summary.json matched-budget.png
bash replay.sh SOURCE_GIT CATALOG_DIR LRG_MANIFEST MPI_VENV MPI_LIBRARY_DIR OUTPUT_DIR
```

[Protocol](PROTOCOL.md) · [Frozen selection](design.json) · [Numerical results](summary.json)
