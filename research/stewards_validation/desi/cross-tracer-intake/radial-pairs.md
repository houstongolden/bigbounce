# When randoms share a sky position and have different redshifts

![Monopole and quadrupole of tagged random pairs in the DESI mock bins](radial-pairs.png)

The zero-lag correction is valid for coincident three-dimensional points.
Matching the angular parent alone permits a scale-dependent monopole and
a nonzero quadrupole. We isolated **1,024 same-angle pairs** constructed
from the checksum-pinned northern low-latitude QSO development randoms.
All results are in units of the selected pairs' total zero-separation
weight product.

| Constructed radial assignment | Monopole at k ≈ 0.0190 h/Mpc | Quadrupole at the same k |
| --- | ---: | ---: |
| Same radius | 1.0000 | 0.0000 |
| Offset 50 h⁻¹ Mpc | 0.8557 | −0.2828 |
| Offset 150 h⁻¹ Mpc | 0.0998 | −1.4495 |
| Cyclic radius reassignment, median offset 456 h⁻¹ Mpc | 0.1069 | −0.2363 |

The even continuum responses per tagged radial pair are j₀(k|Δχ|)
and −5j₂(k|Δχ|). The quadrupole includes the standard factor of
five and can therefore exceed the zero-lag monopole weight in magnitude.
Gauss–Legendre quadrature agreed with the spherical Bessel formula to
**2.65 × 10⁻¹⁴** or better. The directly summed lattice shifted the
quadrupole by up to **0.00104** relative to the continuous angular
average over the same mode magnitudes. The two first-point orders agreed
to roundoff for this same-direction construction. The native FFT
calculation uses the same local line-of-sight convention, and discrete
shells need their actual binning when comparing estimators.
[Estimator and direct pair API](https://pypower.readthedocs.io/en/latest/api/api.html)

## Intake decision

Use the position-checked integer join for a white self-pair subtraction.
Record angular matches with differing radii separately. For the continuum
monopole, a sufficient bound on the absolute error from treating those
tagged terms as white is k² times the weighted mean of Δχ², divided by
six. This follows by angular averaging 1 − cos x ≤ x²/2. The bound uses
nonnegative pair weights and applies to this term alone. At k = 0.02 h/Mpc,
a weighted RMS difference of 12.24 h⁻¹ Mpc or less is sufficient for a
one-percent monopole bound. A separate
quadrupole check and the survey window still matter. The paired
LRG–QSO catalogs are needed to measure the actual offsets and determine
whether keeping those finite-separation terms affects the inference.
[Measured coincident and disjoint control](fft-partial-overlap.md)

Codex ran the sampled calculation on the Pro in **6.97 seconds** using
one CPU thread and 1.68 GiB peak resident memory. The numerical receipt
reproduced byte for byte. Claude Code Opus 5.5 independently derived both
even-multipole responses and checked the order symmetry without seeing
the outputs. The cyclic reassignment is an artificial stress test that
preserves the unweighted radius set. These results give only the tagged
pair term. They include neither unmatched cross pairs nor survey-window
normalization. No LRG or reserved catalog was opened, and no RunPod compute
was used.

[Protocol](radial-pair-protocol.md) · [Numerical receipt](radial-pair-results.json) · [Evaluator](radial_pairs.py) · [Figure source](plot_radial_pairs.py)
