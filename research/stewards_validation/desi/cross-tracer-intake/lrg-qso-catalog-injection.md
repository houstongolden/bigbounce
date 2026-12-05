# Object-level injections validate the DESI window convention

![Monopole and quadrupole errors for grid injections with compensation applied before or after the signal](lrg-qso-catalog-injection.png)

At the actual random-catalog positions, we injected the same plane wave into LRGs and QSOs and measured both tracer orders. We compared those spectra to two grid injections using the same masks. **The window convention, which compensates the second painted mask before injecting the wave, reproduced the catalog monopole to within 0.0091% and the quadrupole to within 1.04%.** Injecting on the grid and compensating afterward produced much larger errors. [Preregistered protocol](lrg-qso-catalog-injection-protocol.md) · [Numerical receipt](lrg-qso-catalog-injection-results.json)

Each of four coherent waves was tested in all four Galactic regions at 96³, with a separate northern low-latitude run at 128³. We summed the cosine and sine phase spectra, held the native FKP normalizations fixed, and used the same first-point line of sight in each comparison. The maximum error was divided by the peak absolute catalog response for the same wave, region, order, and multipole. The table gives the largest errors across regions and orders at 96³.

| Injected k (h Mpc⁻¹) | Monopole, compensate after | Quadrupole, compensate after | Monopole, compensate first | Quadrupole, compensate first |
| ---: | ---: | ---: | ---: | ---: |
| 0.00221 | 0.46% | 1.45% | 0.0000067% | 0.42% |
| 0.00659 | 6.92% | 21.55% | 0.000085% | 0.95% |
| 0.01021 | 19.79% | 36.26% | 0.00037% | 0.71% |
| 0.01668 | 79.19% | 108.89% | 0.0091% | 1.04% |

The figure shows logarithmic error scales. Shading covers the four 96³ regions after taking the larger error over the two tracer orders. The solid and dashed lines show the northern low-latitude case at 96³ and 128³. In that case, the highest-wave late-compensation quadrupole error falls from 73.73% to 35.46% on refinement. The compensation-first error falls from 1.03% to 0.55%.

## Why the order of compensation matters

For a uniform mask and one alias-free mode q, object-level assignment multiplies the plane-wave Fourier amplitude by its three-dimensional TSC transfer W(q)=∏ᵢ sinc(nᵢ/N)³ for q=2πn/L and normalized sinc(x)=sin(πx)/(πx). The cross then has a factor W(q)², canceled by the two inverse transfers. A wave introduced after painting the uniform mask never passed through assignment. Applying the same output compensation then boosts the power by W(q)⁻². At the highest tested input wave, this uniform-mask excess is 85.8% for the 96³ mesh and 41.4% for 128³. The actual survey masks broaden the response, so the uniform-mask calculation explains the mechanism and its resolution dependence without predicting the detailed error in each region.

The independent tensor estimator agreed with native pypower to 2.18×10⁻¹⁵ against the peak multipole for the first wave in the northern low-latitude region, in both orders and both phases. Swapping the catalog monopoles changed them by at most 2.72×10⁻¹⁶ against their peaks over the full experiment. [Estimator reference](https://pypower.readthedocs.io/en/latest/api/api.html)

These injections use signed linear weights on fixed random catalogs and cover four coherent input waves. They do not include independent sampling of objects, shot-noise calibration, realistic anisotropic population mocks, or an integral-constraint recovery test. The result validates the compensation convention in the tested setting. Recovering a physical parameter or a regional covariance still requires an independently allocated ensemble.

Claude Code with Opus 5.5 on the Pro independently checked the uniform-mask mechanism and cautioned that interlacing does not eliminate every alias. The quoted uniform-mask values use the product over all three components of the oblique wave. Errors are normalized to the peak response within a multipole, so a zero crossing in an individual bin is not the denominator.

## Replay

The Pro ran the 20 configurations in 95.67 seconds with one CPU thread and one MPI rank, peaking at 3.62 GB resident memory. A fresh run reproduced the catalog receipt byte for byte. The earlier Gaussian receipt also reproduced after allowing the shared geometry helper to accept the 128³ refinement. No RunPod credits were needed. In the pinned [native spectrum environment](lrg-qso-native.md), run `python lrg_qso_catalog_injection.py CATALOG_DIRECTORY mock1-lrg-official.json lrg-qso-native-results.json lrg-qso-catalog-injection-results.json`. Use `python plot_lrg_qso_catalog_injection.py lrg-qso-catalog-injection-results.json lrg-qso-catalog-injection.png` for the figure.
