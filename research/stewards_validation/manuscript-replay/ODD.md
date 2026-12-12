# A frequency-independent estimate for the odd polarization

Consider the axisymmetric action and expanding wave frame of the [directional draft](direction.pdf). This supplement keeps the position terms omitted from the principal odd equation on page 8. The estimate uses the shifted velocity below. It needs no positive lower cutoff on the nonzero wave number in that norm.

## Why a negative mass term is insufficient

Use ψ for the off-diagonal metric amplitude and z = sin²θ for the physical angle. In the [metric expansion](direction_adm.py), eliminating the odd shift gives η = 4mψ. The exact odd Lagrangian per background volume is

    ψ̇² − (Fk² + M)ψ²,      M = 2m² − 4δ² = 9s² z(2−3z).

For perpendicular propagation M is negative when s ≠ 0. The shift and rotation terms are essential. Put r = 3sz. The shear law ṡ = −3Hs and angular drift ż = 6sz(1−z) imply

    M = ṙ + 3Hr − r².

Thus the time operator factors as (∂t + 3H − r)(∂t + r). Equivalently completing the square in the volume-weighted action introduces only the boundary term ∂t(volume × rψ²). Define

    u = √F k ψ,       v = ψ̇ + rψ,       A = Ḟ/(2F) − H − 2s.

Since k̇/k = −H − (2−3z)s, the angular terms cancel in the first diagonal entry. The exact evolution is

    u̇ = A u + √F k v
    v̇ = −√F k u + (−3H + r)v.

The two frequency terms cancel in the derivative of E = u² + v². For nonzero initial data and positive F, the logarithmic derivative of √E is a weighted average of A and −3H + r. With positive shear it lies between min(A, −3H) and max(A, −3H + 3s). This argument also applies to complex amplitudes by summing real and imaginary energies.

## Interpretation

The norm depends on the physical wavelength. As k approaches zero, bounded √E alone does not uniformly control ψ or the unshifted velocity. The zero frequency row in the numerical check is the limiting two-variable flow, not an additional homogeneous metric mode. No bound on the even sector, primordial power spectrum or nonlinear perturbations follows from this calculation.

[Symbolic check and numerical flow](odd_energy.py) · [Output](odd-energy.txt). Quadrature on the central seed estimates the lower and upper envelopes as 0.525608 and 1.901464. The flow check includes three directions and five ratios per direction, with a determinant test against the integrated trace. These envelopes need not be sharp. Run `python -B odd_energy.py` with the dependencies of the [proper-time replay](PROPER-REPLAY.md).

## Uniform interval bound

For the cubic correction on the [calibrated seed box](ANGLE-CERTIFICATE.md), the ratio √(E_exit / E_entry) for every nonzero wave and nonzero odd state satisfies

    0.5238 < √(E_exit / E_entry) < 1.9082.

[Arb implementation](odd_certificate.py) · [Interval output](odd-certificate.txt). Run `python -B odd_certificate.py` with python-flint 0.9.0 and assertions enabled. The 256-bit run encloses the rates on 1,312 incoming and 4,267 outgoing cells. Within each accepted Picard step the order-20 Taylor remainder is taken over the full tube. Subdivision encloses the state across each subinterval. The code unions the three slopes A, −3H and −3H + 3s, divides by the positive field speed and multiplies by the absolute field width. The incoming branch is computed backwards from the bounce but integrated in the increasing-field direction. Summing the intervals and exponentiating their endpoints gives the displayed bounds after rounding outward. The executable also asserts the looser half-to-two threshold.

This is an internal interval result for the stated action, calibration and two surfaces. Independent reproduction and priority checks remain open.

## Precedent and a second evolution

The angular mass has a direct precedent. Compare [Gümrükçüoğlu, Contaldi and Peloso, Eq. B.23](https://arxiv.org/pdf/0707.4179#page=22). Only for this comparison take Einstein gravity with a canonical scalar and F = 1. Use their axial and transverse scale factors a and b, Hₐ = H + 2s, Hᵦ = H − s, T = φ̇²/(2Mₚ²), and z equal to the transverse fraction of squared physical momentum. Their conformal time satisfies dt = a dη. Setting the canonical amplitude proportional to bψ eliminates the first derivative. Its frequency squared divided by a² is

    k² + M − Ḣᵦ − Hᵦ² − HₐHᵦ
    = k² − Hₐ² − Hᵦ² + T + (Hₐ − Hᵦ)²(1−z)(1+3z).

The equality uses Ḣ = −T − 3s² and ṡ = −3Hs. The right side is B.23 in physical momentum variables. Their B.24 also contains the coefficient −Hᵦ + (Hₐ − Hᵦ)z associated with the shifted derivative. We claim no priority for decoupling, the Einstein-scalar frequency or the appearance of this shift. This comparison does not show that their matter model implements the cubic correction. Priority of the particular interval application remains open.

[Comparison code](odd_compare.py) · [Results](odd-compare.txt). Run `python -B odd_compare.py /path/to/bianchi-dhost-axial` using the [pinned solver](ADM-CHECK.md#comparison-with-the-transfer-code). The script checks the equation identity, then takes the odd block of the original probe matrix, solves the velocity and shift together and propagates unshifted canonical variables with RK45 in field time. Only the endpoint readout uses the shifted norm. The two singular values at each of 12 nonzero waves agree with the rounded proper-time results to 4.41 × 10⁻¹⁰ relative. This internal comparison tests the sampled evolution. It does not independently validate the interval arithmetic.

## Second enclosure and transient growth

Can the shifted odd amplitude grow substantially within the bounce and return close to its starting value at exit? For the same cubic seed box the directed MPFR calculation gives these outward-rounded bounds on √(E_later / E_earlier).

| Time pair | Lower bound | Upper bound |
| --- | ---: | ---: |
| Entry to exit | 0.525607 | 1.901466 |
| Any ordered pair between entry and exit | 0.525600 | 1.902233 |

The second line includes pairs that straddle the bounce and pairs on the same branch. It bounds amplification relative to any earlier instant in the interval. These are enclosures, not measured extrema. The shifted norm remains essential.

[Source](odd_mpfr.cpp) · [Build](odd_mpfr.sh) · [Output](odd-mpfr.txt). Run `bash odd_mpfr.sh odd-build` with a fresh directory and the [directed MPFR dependencies](ANGLE-CERTIFICATE.md). The original C++ stepper advances the background with order 16 at 192 bits. Unlike the Arb cell sums, this calculation integrates Taylor polynomials of the logarithmic rates.

Divide A, −3H and −3H + 3s by y to obtain field slopes a, b and c. Enclose each slope over a step using its degree-14 expansion at the start and an interval coefficient for degree 15 over the entire Picard tube. For step h the mean of a monomial of degree j is hʲ/(j+1), valid for either sign of h. On 2,990 steps the three slope ranges are disjoint. Their order is fixed, so the integral of the minimum and maximum can be bounded by the hull of the three integrated slopes. For the remaining five steps use the hull of the full ranges times the absolute step width. Multiplying the means by absolute width gives the increasing-field orientation on both branches.

For a subinterval extend the logarithmic rate by zero outside the chosen pair of times. Include zero as a fourth candidate slope. Require separation from zero as well as pairwise separation before using integrated means. Otherwise use the range hull with zero. This bounds all possible subintervals simultaneously, without selecting times on a grid. The weaker half-to-two subinterval test is asserted in code. The tabulated tighter subinterval values come from the directed output.

Two integral identities test the signed sums on each branch separately. From the shear equation and the definition of A,

    ∫ b dφ = Δ log s
    ∫ (3a − 3b + 2c) dφ = (3/2) Δ log F.

Each output branch lists the shear and tensor residual intervals in that order. All four contain zero with absolute bounds below 3.4 × 10⁻¹⁶. Removing the shear correction from the second identity fails on both branches. These checks use the same background equations and authorship as the first implementation. Independent external replication is open.

## Scope relative to earlier studies

* [The decoupled cross mode in axisymmetric inflation](https://arxiv.org/pdf/0707.4179#page=22) gives the direct frequency precedent discussed above.
* [Gravity Waves Signatures from Anisotropic pre-Inflation](https://arxiv.org/abs/0807.1335) studies amplification in expanding and contracting Kasner geometries. [Furuya, Niiyama and Sendouda](https://arxiv.org/abs/1609.02785) analyze directional amplification with triaxial anisotropy. A finite bound on a regular time interval in this shifted norm cannot exclude growth in those settings.
* [Observational consequences of Bianchi I spacetimes in loop quantum cosmology](https://arxiv.org/abs/2006.01883) follows perturbations through an anisotropic bounce and inflation. This calculation specifies neither an incoming quantum state nor a late-time spectrum.
* [DHOST Bounce](https://arxiv.org/pdf/2002.08269#page=8) treats tensor perturbations of its bounce background. The present calculation depends on the explicit profile sign, action and shear calibration in the review draft.

The question for priority review is whether an equivalent uniform finite-interval estimate already exists for this action, norm and calibration. A targeted comparison cannot settle that question. Directional amplification, tensor propagation through a bounce and the Einstein-scalar mode equation all have precedents.

[Unshifted velocity and metric control](ODD-METRIC.md) gives the regular estimate and a counterexample if the gradient is removed.
