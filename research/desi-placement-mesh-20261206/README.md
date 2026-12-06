# The DESI placement effect survives mesh refinement

At 192³, reassigning the released LRG and QSO random redshift–weight tuples
within the same sky groups still changed mock 1's cross-monopole by up to
**13.6595% of the regional baseline peak**. Halving the assignment cell
width from 96³ to 192³ changed any individual paired placement shift by at
most **0.02837 percentage points** on that same scale. All 288 paired
shifts met the preset 0.5-point numerical criterion for each comparison.

![Cross-monopole placement shifts and their paired mesh differences](mesh-placement.png)

| Mesh pair | Largest paired change | Within 0.5 percentage points |
| --- | ---: | ---: |
| 128³ minus 96³ | 0.02449 points | 288 of 288 |
| 192³ minus 128³ | 0.00857 points | 288 of 288 |
| 192³ minus 96³ | 0.02837 points | 288 of 288 |

At 192³, the largest binwise RMS was 2.9933% and 8.2680% in the northern
low- and high-latitude regions. The corresponding southern values were
8.2746% and 7.0160%. The largest individual shift was positive and
occurred in the third draw in the southern low-latitude region at
k = 0.011056 h/Mpc. All reported shifts and differences use each
region’s fixed 96³ baseline peak. The RMS summaries stored alongside the
raw per-mesh arrays instead use the native peak for that individual mesh.

The sets of Fourier mode IDs and Hermitian weights matched exactly.
The same random-index permutations were used on each mesh. Each
unperturbed field product matched its native estimator to within
6.80 × 10⁻¹² of the regional peak, and the three factorial terms
reconstructed the direct paired change to within 9.69 × 10⁻¹⁵.
The 96³ results reproduced the archived baseline and all paired terms
within the prespecified bridge tolerance.

## Scope

This is one already-shuffled public development realization with eight
redshift–weight reassignments per region, the same physical Fourier shells,
and the same interlaced TSC estimator. It measures mesh sensitivity of
the conditional placement result over these settings. The numerical
criterion is not a confidence interval. Finite random placement remains
part of the experiment at every resolution. The correction for the radial
integral constraint still requires the matching data-independent random
arm, the same selection and estimator, and an assigned ensemble.
[Original placement test](https://github.com/Hubify-Projects/bigbounce/tree/5a3e897d87e0bf949af2e452444565d699e64698/research/desi-placement-control-20261205)
· [Published matched-shuffle method](https://arxiv.org/html/2604.05213v1#S3.SS3)

## Replay and measured resources

Use the original placement run's pinned [estimator checkout](https://github.com/houstongolden/bigbounce/tree/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/cross-tracer-intake)
and MPI environment. Set PYTHONPATH to its cross-tracer-intake directory.
The original placement JSON is on the source branch linked above.

    python mesh_replay.py CATALOG_DIR mock1-lrg-official.json lrg-qso-native-results.json placement.json meshes.json
    python reduce.py meshes.json summary.json
    python geometry_receipt.py geometry.json
    python verify_reduction.py meshes.json summary.json verification.json
    python plot.py summary.json mesh-placement.png

The full run took 298.39 seconds on the Pro with one MPI rank and one
BLAS thread. Peak resident memory was 7.47 GB, and the eight input
catalogues total 5.30 GB. At that measured throughput 50 such controls
would take about 4.1 serial CPU hours, excluding transfer and the
independent-random arm. Keeping all comparable catalogues at once would
use about 265 GB. Stream one realization at a time once assigned.
No RunPod credits or reserved catalogues were used.

[Protocol](protocol.md) · [Raw per-draw outputs](meshes.json) · [Fixed-scale summary](summary.json) · [Mode identity receipt](geometry.json)
