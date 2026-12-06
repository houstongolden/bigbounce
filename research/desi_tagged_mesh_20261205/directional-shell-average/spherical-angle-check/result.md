# Spherical-rule sensitivity at one DESI input wavelength

All three spherical quadratures returned a negative response in
both tracer-order quadrupoles at the registered output centroid
0.011056 h/Mpc. At the same input radius, the single-direction
calculation returned a positive response in both. The earlier exact
36-pair lattice-shell average was negative in the same bin.

| Response | QSO first | LRG first |
|---|---:|---:|
| One incident direction | +3.223 | +2.374 |
| 36 antipodal lattice pairs | −0.603 | −0.539 |
| Spherical order 11 | −0.557 | −0.506 |
| Spherical order 17 | −0.544 | −0.495 |
| Rotated spherical order 17 | −0.549 | −0.498 |

Values are in units of each order-17 channel's peak absolute response
across the nine output bins. Relative to that peak, the largest pairwise
change at the registered bin is 1.34% for QSO first and 1.11% for LRG
first. Over all nine bins, the pairwise changes reach 10.26% and 7.56%.
The exact lattice curve differs from order 17 by up to 11.81% and
10.10%. Thus the registered-bin sign persists across these checks,
while the shape of the full response remains sensitive to averaging.

The sparse four-pair calculation reproduced an independently painted
response to within 9.65 × 10⁻¹⁵ at a specified direction and verified
antipodal invariance. It compared the exact j₀ spatial-pair weights with
the three numerical quadratures. The unrotated order-17 rule had a
largest absolute j₀ error of 0.0694 across those synthetic pairs. Generic
long-separation angular probes at kr = 30 and 60 had larger errors.
These controls identify a limit of finite angular integration without
measuring the error of the masked survey aggregate. The tested signs
therefore provide sensitivity evidence for the one development mask
and radius. An angular error bound and held-out verification remain open.

The Pro evaluated 128 distinct antipodal directions in 244.17 seconds
on one local CPU rank, plus the separate representative anchor.
All runs used the frozen 96³ first-point two-subgrid operator, the public
mock-1 southern QSO–LRG random support and weights, and the same physical
input k = 0.010213 h/Mpc. Codex/Astra and the signed-in Grok Bot reviewed
the angular method independently. The [SciPy Lebedev reference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.lebedev_rule.html)
defines the angular rules.

See [the replay instructions](README.md) for the frozen inputs and commands.
