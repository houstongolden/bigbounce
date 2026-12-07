# The 39/25 radial allocation missed its northern transfer target

On the northern high-latitude footprint of public DESI DR1 EZmock 1, a frozen allocation of 39 QSO and 25 LRG draws lowered estimated first-shell Monte Carlo error by **4.0%**, short of the prespecified **5%** target. Its greatest shell-wise standard-error increase was **2.4%**, inside the **5%** cap. The earlier southern check passed both criteria. Retain 32/32 as the reference for independent-mock validation.

![Standard-error ratios for all nine shells in the northern and southern high-latitude footprints. The northern curve misses the first-shell target and stays under the all-shell ceiling.](transfer.png)

| Footprint | First-shell ratio, target ≤0.95 | Maximum shell ratio, target ≤1.05 | Painting time, 32/32 → 39/25 |
| --- | ---: | ---: | ---: |
| North Galactic Cap | 0.96003 | 1.02393 | 134.75 → 123.80 s |
| South Galactic Cap | 0.93750 | 0.93752 | 87.01 → 80.20 s |

In the north the first-shell standard error fell from 3.676 to 3.529 percentage points of its native spectral peak. The highest north ratio occurred at 0.01106 h/Mpc. The allocations use overlapping prefixes of a crossed draw bank. Their estimated timings sum painting calls and exclude setup and pair cross-products. The northern run took 174.64 seconds on one local CPU rank and used 2.98 GB peak RSS.

The paired crossed-axis resampling (4,096 draws for each method) met both point criteria in 40.6% of fixed-prefix draws and 76.6% of exchangeable-prefix draws. Their 95th percentiles for the maximum shell ratio were 1.194 and 1.074. The sensitivity to the resampling method limits what the point estimate can support. The two footprints are from a single development realization. These results describe random-draw error conditional on fixed catalogs, weights and selection curves. They do not estimate survey covariance, a cosmological parameter or differences across realizations. Air's reserved mocks stayed sealed. [DESI DR1 mock catalog documentation](https://data.desi.lbl.gov/doc/releases/dr1/#lss-mock-catalogs)

## Verification and replay

- The protocol and implementation were hashed before painting. The 71 northern draw fingerprints are distinct and disjoint from the previous banks and historical footprints. The pinned native spectrum reproduced exactly and bilinear closure reached 8.16e-15 of the native peak.
- The reduction independently recovered all 36 allocation-shell interaction terms from squared 2×2 contrasts across the two footprints. It reproduced the earlier southern ratios and used the same fixed standard-error criterion on the northern result.
- Claude Code Sonnet 5.5 reviewed the design before seeing results through first-party OAuth. It identified the shared-prefix dependence and the need to keep the same crossed axis indices in both allocations. It also recommended predeclaring independent-mock sample size and testing an upper uncertainty bound across the nine shells. Negative individual variance components are retained. A nonpositive total variance fails the reduction.

Run `bash replay.sh SOURCE_GIT CATALOG_DIR LRG_MANIFEST MPI_VENV MPI_LIBRARY_DIR` with the public development mock 1 FITS files and `mock1-lrg-official.json` from the earlier custody packet. Fetch the [southern archive](https://github.com/houstongolden/bigbounce/tree/41a56e7d3ec52c41fd1917a7968db55c65143ef2/research/desi-radial-minimax-20261206) so Git can resolve the pinned parent inputs. The same archive supplies `sensitivity.py` for both bootstrap treatments. The reduction and resampling outputs reproduced byte-for-byte on a second execution. The standalone replay script was syntax-checked. Replay timings vary. `result.json`, `summary.json` and `resampling-north.json` record the measured data and reductions.
