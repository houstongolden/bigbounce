# DESI cross-window recovery with independent Gaussian sky injections

![Paired quadrupole difference from 96 injected skies and RMS error under matched or swapped windows](lrg-qso-injection.png)

An independent Gaussian-field generator and Fourier estimator tested the two published windows on the public mock-1 northern low-latitude geometry. Both surveys saw the same 96 paired Gaussian skies, with cross-correlation 0.65. The known isotropic cross-power was 6,500 and 3,900 (h⁻¹ Mpc)³ in the two active input bands. We measured the first-point P0 and P2 without calling the pypower spectrum or window calculation. [Frozen protocol](lrg-qso-injection-protocol.md) · [Numerical receipt](lrg-qso-injection-results.json)

| First tracer | Exact grid amplitude recovered (mean ± SE) | Matched-window quadrupole RMS error | Swapped-window quadrupole RMS error |
| --- | ---: | ---: | ---: |
| QSO | 0.973 ± 0.018 | 3.24 | 67.06 |
| LRG | 0.975 ± 0.018 | 4.00 | 66.74 |

Amplitude is relative to the injected cross-power including the factor 0.65. The true amplitude is 1. SE is the standard error over 96 skies. The RMS columns compare each native window prediction directly against the exact periodic-grid expectation, across nine output bins, in (h⁻¹ Mpc)³. They measure deterministic shape errors independently of the 96-sky mean. The matched windows reduced the quadrupole RMS error by factors of 20.7 and 16.7. The monopole error was 16.44 for either window in either order. Swapping the window shifted the shared amplitude fit by about 0.2 percentage points in each order, with opposite signs. The fit uses unweighted P0 and P2 samples, so the larger monopole dominates that scalar check.

## Independent forward calculation

The only pypower operation in the injection runner is painting the two verified random masks. We used native TSC assignment and interlacing, multiplied each random mask by its own data-to-random weight ratio, and reused the frozen cross normalization. For each order, both TSC compensation factors act on its second mask before injection. This is a controlled periodic-grid representation of the window. The [object-level plane-wave test](lrg-qso-catalog-injection.md) separately checks that convention by injecting before assignment and compensation.

NumPy draws generated two correlated Gaussian fields at the specified discrete top hats. The first-point quadrupole was computed by Fourier transforming the first weighted field multiplied by the six distinct products of local direction cosines, then contracting with the corresponding Fourier direction cosines. Fourier averages included the multiplicities of real-field conjugate modes. The exact expectation used the transform of the circular cross-correlation of the masks multiplied by the injected two-point covariance. This expectation leaves no sampling error from the 96 skies.

The exact periodic-grid monopoles agree under exchange. The two continuum windows also predicted the exact grid quadrupole difference closely. Its maximum magnitude was 132.79, versus 133.11 for the matched continuum windows. The largest paired-mean quadrupole discrepancy across the nine bins was 1.35 standard errors. This is a descriptive check over the tested bins, with no multiple-bin significance claim.

The exercise tests an isotropic injection, the stated mesh representation and one public geometry. Anisotropic and odd wide-angle injections, object-level assignment and radial integral constraints, and covariance from a separately allocated DESI ensemble remain open.

Claude Code with Opus 5.5 on the Pro independently checked the normalization and scope. It confirmed the use of a discrete periodic expectation, the conditional fixed-mask interpretation, and that the order comparison applies before symmetrizing the estimator.

## Replay

The Pro ran 96 paired skies in 29.53 seconds with one CPU thread and one MPI rank. Peak resident memory was 2.41 GB. A fresh replay reproduced the numerical receipt byte for byte. It required no RunPod credits. In the pinned environment for the [native spectra](lrg-qso-native.md), run `python lrg_qso_gaussian_injection.py CATALOG_DIRECTORY mock1-lrg-official.json lrg-qso-native-results.json lrg-qso-window-results.npz lrg-qso-injection-results.json`. Generate the figure with `python plot_lrg_qso_injection.py lrg-qso-injection-results.json lrg-qso-injection.png`.
