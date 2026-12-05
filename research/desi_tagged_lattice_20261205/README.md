# How much does the finite Fourier lattice change the tagged DESI pair term?

The angular continuum approximation passed the prespecified 1% threshold in the larger confirmation for both tested multipoles. For the 1,175,167 eligible shared random pairs, the confirmation’s worst simultaneous 95% upper bounds were **0.0662%** of the native monopole peak and **0.6951%** of the native quadrupole peak. We evaluated 16,384 weighted draws per region from the public DESI DR1 mock-1 catalogs.

![The bounds tightened below one percent for both multipoles in the confirmation](desi-tagged-lattice.png)

The initial 4,096-draw pilot bounded the monopole below 0.133% of its native peak and left the quadrupole inconclusive at 1.389%. The independently seeded confirmation used the same cuts, pair weights, Fourier modes and 1% decision threshold. The two sets of draws were kept separate. The confirmation confidence level covers all 72 comparisons in that run.

## What was measured

Each pair consists of a luminous red galaxy random point and a quasar random point sharing a sky position but assigned distinct redshifts. For each sampled pair the exact point-level sums use all native cubic Fourier mode directions in each shell. The corresponding continuum result uses the same mode magnitudes, with angular averages j₀(kΔχ) and −5j₂(kΔχ). The code subtracts those quantities draw by draw and scales the weighted estimate and bound to the matching native raw peak. The direct mode-sum fixture agreed with the existing separate implementation to rounding precision.

This constrains one angular-discretization error in the tagged same-angle pair term. It excludes mesh painting, interlacing, larger-separation correlations, other random pairs, survey covariance, and physical sensitivity. In the earlier native analysis, swapping the tracer that defines the first-point line of sight changed the raw quadrupole by 28–69% of its peak. That comparison tests a different effect. The tagged point-pair contribution considered here is invariant under reversing its endpoints. [Native tracer-order measurement](https://github.com/houstongolden/bigbounce/blob/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/cross-tracer-intake/lrg-qso-native.md)

Claude Sonnet 5.5, via the signed-in Claude Code session on the Pro, independently derived the kernels, parity identities and confidence-bound formula from the protocol. The model did not see either numerical run.

## Replay

The [pilot protocol](protocol.md), [confirmation protocol](confirmation.md), [pilot counts and bounds](results.json), and [confirmation counts and bounds](confirmation.json) record both decisions. Use the [pinned DESI estimator tree](https://github.com/houstongolden/bigbounce/tree/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi). Its [LRG manifest](https://github.com/houstongolden/bigbounce/blob/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/cross-tracer-intake/mock1-lrg-official.json), [QSO manifest](https://github.com/houstongolden/bigbounce/blob/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/manifest-estimator/mock1.manifest.json) and [native receipt](https://github.com/houstongolden/bigbounce/blob/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/cross-tracer-intake/lrg-qso-native-results.json) identify the exact inputs. Download only those eight public files and preserve their names. [DESI DR1 mock catalogs](https://data.desi.lbl.gov/doc/releases/dr1/#lss-mock-catalogs) · [DESI data citation and acknowledgments](https://data.desi.lbl.gov/doc/acknowledgments/)

Run in the pinned development Python environment, with `SOURCE` pointing to the pinned DESI estimator directory and `CATALOG` to the downloaded development FITS directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH="$SOURCE/cross-tracer-intake:$SOURCE/fit-dev"
python check.py "$CATALOG" "$SOURCE/cross-tracer-intake/mock1-lrg-official.json" \
  "$SOURCE/cross-tracer-intake/lrg-qso-native-results.json" results.json
python check.py "$CATALOG" "$SOURCE/cross-tracer-intake/mock1-lrg-official.json" \
  "$SOURCE/cross-tracer-intake/lrg-qso-native-results.json" confirmation.json --sample 16384 --seed 2026120502
python plot.py
```

Data attribution: DESI Collaboration et al., *Data Release 1 of the Dark Energy Spectroscopic Instrument*, AJ 171, 285 (2026). This project uses DESI’s CC BY 4.0 public mocks and reports derived statistics. DESI construction and operations are managed by Lawrence Berkeley National Laboratory, with support from the U.S. Department of Energy Office of Science and DESI partners. See the [release citation](https://ui.adsabs.harvard.edu/abs/2026AJ....171..285D/abstract) and [full collaboration acknowledgments](https://data.desi.lbl.gov/doc/acknowledgments/#acknowledgments).
