# Does native mesh assignment make tagged DESI pairs sensitive to tracer order?

The largest estimated change from reversing first-point tracer order was **0.043% of the corresponding native quadrupole peak** in a weighted 64-pair diagnostic on released DESI mock 1. It occurred in the southern low-latitude region at k ≈ 0.0190 h Mpc⁻¹. Its Monte Carlo standard error was **0.020 percentage points**. Both numbers describe the sample. The peak was selected across bins and regions, and the standard error refers to that bin. It does not provide a simultaneous upper bound.

![Signed mesh effects and one-standard-error bars for each of four regions](desi-tagged-mesh.png)

| Region | Largest sampled quadrupole change between mesh orders | Standard error at that bin |
| --- | ---: | ---: |
| North, low latitude | 0.0258% | 0.0222 percentage points |
| North, high latitude | 0.0327% | 0.0326 percentage points |
| South, low latitude | 0.0429% | 0.0204 percentage points |
| South, high latitude | 0.0102% | 0.0267 percentage points |

The largest sampled mesh-minus-point quadrupole difference in either order was **0.0236% of the corresponding native peak**. For context, the full prior mock reduction, which includes all pair terms, measured **28.1%–68.9%** peak-normalized quadrupole changes when reversing tracer order. The tagged-pair result isolates one contribution. These estimates do not certify an ensemble-wide bound, explain the other terms in the native order gap, or calibrate the physical estimator. [Full native mock reduction](https://github.com/houstongolden/bigbounce/blob/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/cross-tracer-intake/lrg-qso-native.md)

[The independent 128-draw confirmation](follow-up.md) reached the prespecified sampling precision in one southern bin and estimated a smaller signed effect.

## What was measured

Each random pair shares a sky angle but has distinct assigned redshifts. Weighted sampling represents the 1,175,167 eligible identities across four regions. The calculation paints each sampled pair on the production-style 96³ mesh, with TSC, interlacing and compensation, under both first-point orders. It uses raw numerators, original random normalization factors and the same k bins. The mesh-based local line of sight can differ between the endpoints because it is evaluated on their respective grids. The axial point-pair calculation has exact reversal symmetry.

Every sample uses a fixed box. A zero-weight row satisfies pypower's two-row box validation and contributes no density. Changing the supplied normalization and scaling both input weights reproduced the expected raw power exactly in the fixture. The four signed Hadamard measurements recovered the explicit weighted sum of the first four pairs to **5.33 × 10⁻¹⁵** in unit-pair numerator scaling. This verifies a way to isolate tagged terms without altering their positions. In a larger catalogue, mutually independent signs with mean zero would isolate those terms in expectation. The required variance and runtime of a many-pair signed calculation have yet to be measured.

Claude Sonnet 5.5 independently checked bilinearity, weight-proportional sampling and sign cancellation using the protocol, before seeing outputs. The signed fixture and the released-data replay were run on the Pro CPU.

## Replay

The [protocol](protocol.md) fixes the sampling and controls. The [results](results.json) contain both orders, signed estimates, errors, and numerical controls. The estimator reads the exact catalogue inputs defined by the [pinned DESI mock-1 package](https://github.com/houstongolden/bigbounce/tree/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi) and checks the [native receipt](https://github.com/houstongolden/bigbounce/blob/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/cross-tracer-intake/lrg-qso-native-results.json). The [point-lattice package](https://github.com/Hubify-Projects/bigbounce/tree/e094894088e11e66272ddb32665c08e4c441930f/research/desi_tagged_lattice_20261205) supplies the comparison function.

In the pinned estimator environment, set `DESI_SOURCE` to its DESI directory, `POINT_PACKAGE` to the point-lattice package directory, and `CATALOG` to the eight verified, named development FITS files. Use one MPI rank and one numerical thread.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH="$DESI_SOURCE/cross-tracer-intake:$DESI_SOURCE/fit-dev:$POINT_PACKAGE"
python measure_mesh.py "$CATALOG" \
  "$DESI_SOURCE/cross-tracer-intake/mock1-lrg-official.json" \
  "$DESI_SOURCE/cross-tracer-intake/lrg-qso-native-results.json" results.json
```

Place a copy of `lrg-qso-native-results.json` beside `plot.py` to reproduce the figure. The held-out matched ensemble and covariance remain separate. Data derived from DESI Collaboration et al., *Data Release 1 of the Dark Energy Spectroscopic Instrument*, AJ 171, 285 (2026). [DESI DR1 mocks](https://data.desi.lbl.gov/doc/releases/dr1/#lss-mock-catalogs) · [Data license and acknowledgments](https://data.desi.lbl.gov/doc/acknowledgments/)
