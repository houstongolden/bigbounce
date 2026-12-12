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
