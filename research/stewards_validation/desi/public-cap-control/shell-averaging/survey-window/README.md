# Shell averaging nearly doubles the latitude contrast in one released DESI development mock

In the already-open DR1 quasar development mock 1, changing only how the windowed prediction is averaged within each Fourier shell moves the joint-cap high-minus-low latitude fit from **10.28 to 19.24 in fNL**. With the first shell removed, it moves from **54.70 to 67.31**. These are changes in an estimator measured on one mock. Its dispersion, mean bias across realizations and observational significance remain unknown.

![For all nine bins the fitted contrast rises from 10.28 to 19.24. Dropping the lowest bin changes the comparison to 54.70 versus 67.31.](measured-contrast.png)

| Bins | Latitude | Theory at mean k | Mode-averaged theory |
|---|---|---:|---:|
| All nine | Low | −50.86 | −59.13 |
| All nine | High | −40.57 | −39.89 |
| Lowest omitted | Low | −82.50 | −93.26 |
| Lowest omitted | High | −27.80 | −25.95 |

The low-latitude fit changes most. Each fit has one interior basin on the independent profile scan. The four archived window matrices reproduce exactly at their original nine output coordinates. With their inputs, normalization and first-order wide-angle treatment fixed, we evaluated the convolved monopole and quadrupole at 679 distinct wave-number magnitudes in the nine bins, weighting each radius by its multiplicity on the development cube. A second optimizer profiles bias independently. The centered fits reproduce the preexisting measured result.

## Why the noiseless control matters

With the same known input in both latitudes and exact radially averaged theory, all 24 individual mask/cut/injection fits recover fNL within 10⁻⁷. Fitting these smooth targets with single-center theory produces an all-bin high-minus-low contrast of −0.031 in the north and −0.132 in the south at zero injection. The largest absolute contrast among all six all-bin cap/injection combinations is 0.396. Applying that number as an additive correction would miss the much larger paired change in the measured mock.

The lowest-bin monopole derivative changes by 0.36%–2.00% across the four masks. In the southern low-latitude quadrupole the corresponding derivative evaluated at the mean is 0.42, versus 1.14 after averaging, in (Mpc/h)³ per unit fNL. Its large relative difference has a small denominator. The model retains the development equal-power loss, random realization, shot subtraction and absence of global, radial and angular integral-constraint corrections. Radial mode averaging does not test angular lattice anisotropy. No observed-sky fits or new mock outcomes enter.

## Reproduction

Use the [fit environment](../../../fit-dev/building.md) with CAMB, pypower and its MPI library. Run `python calculate.py` and `python measured.py`. Both readers load the supplied numerical window geometries with pickle disabled, reconstruct and compare the original matrices to the committed portable arrays, then compute the averaged predictions. The optional geometry exporter is for trusted, locally generated pypower outputs. Do not use it on untrusted pickle files. [Noiseless protocol](protocol.md) · [Measured protocol](measured-protocol.md) · [Noiseless results](noiseless.json) · [Measured results and profile checks](measured.json) · [Parent shell geometry](../README.md)

A [paired residual-path test](residual-path/README.md) separates the noiseless fitted-spectrum contribution from the additional shift when the actual mock residual is restored. It uses the same two-cap estimator at every step.
