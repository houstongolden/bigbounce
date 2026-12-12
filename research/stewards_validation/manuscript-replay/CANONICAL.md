# Crossing the directional constraint zero at finite wavelength

**Result for the specified quadratic action.** On the [calibrated cubic interval](ANGLE-CERTIFICATE.md), each fixed finite nonzero Fourier covector has a unique regular linear evolution through its D zero. In transverse spatial gauge the three position and three momentum amplitudes propagate symplectically. The lapse and shift can be recovered there. This argument applies mode by mode. A [separate estimate](UNIFORM.md) treats high frequencies in a constrained norm.

[Symbolic derivation and solver comparison](canonical_block.py) · [Results](canonical-check.txt) · [Interval signs](crossing-order.txt) · [Sign check](crossing_order.py)

## The cancellation

Use the [pinned ADM convention](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/oblique_dhost.py). Write the quadratic Lagrangian as V times a symmetric form M on positions q, velocities and auxiliaries, with V the background volume. At an instant choose an orthonormal frame with the physical wave direction first. Denote the expansion tensor by H and its trace by θ. For the block excluding positions the perturbed numerator of the mixed extrinsic curvature is H + εE, where

    H = [ ℓ    m    j  ]      E = [ −ξ     −σ/2   −ρ/2 ]
        [ m   p+t   r  ]          [ −σ/2   u+v      w  ]
        [ j    r   p−t ]          [ −ρ/2    w      u−v ].

The last two rows carry transverse log velocities u, v, w. Shift amplitudes ξ, σ, ρ include the physical wavenumber. Setting positions to zero extracts the block because derivatives of the moving polarization frame multiply positions. They remain in the evolution equations.

Set n = 1+εα, b = γy³, U = X P_X + 2X² P_XX for the matter pressure P. Extract the coefficient of ε² from

    [tr((H+εE)²) − tr(H+εE)²]/(2n) + b tr(H+εE)/(3n³) + ε² U α²,

where the second trace is squared after taking the trace. Define D = p−b/2, B = p+ℓ−b and C = U+θb+3b²/4. The resulting seven-variable form is

    −ũ² + ṽ² + ŵ² + 2ũ ξ̃ + σ̃²/4 + ρ̃²/4 + C α²,

with ũ = u−Dα, ṽ = v−tα, ŵ = w−rα, ξ̃ = ξ+(B−D)α, σ̃ = σ+2mα and ρ̃ = ρ+2jα. This triangular substitution has determinant one. Consequently

| Variables solved together | Determinant of the corresponding block of M |
|---|---:|
| Lapse and three shifts | −D²/16 |
| Three velocities, lapse and three shifts | **−C/16** |

These determinants use the coefficient matrix, half the ordinary Hessian. The full inverse divides by C and never by D. The script also sets p = b/2 before directly computing the determinant as a separate exact check.

## Evolution and limitations

Use the momentum π = (∂L/∂q̇)/2. The joint block multiplies the vector of velocities and auxiliaries with right-hand side (π/V,0) minus the position block acting on q. The Euler–Lagrange equations give π̇ = V M[q,:] times the assembled state. Equivalently, substitute the stationary velocities and auxiliaries in π·q̇ − L/2 to obtain a smooth quadratic Hamiltonian. Hamilton's equations preserve the symplectic form even for time-dependent coefficients. Dividing the generator by the positive background y to use field time preserves that property.

The interval enclosure gives C > 3.7 × 10⁻⁸ and y > 0.0084. Finite positive scale factors preserve a nonzero physical wavevector. Uniform-field slicing uses y ≠ 0 and the longitudinal and transverse spatial gauge conditions can be solved for any nonzero Fourier wavenumber. A smooth transverse frame exists along each trajectory. The resulting coefficients are continuous on a compact interval. Existence and uniqueness for the linear system give a finite invertible transfer for each such mode, in both time directions. This reasoning assumes the stated gauge-fixed ADM action and applies only on the enclosed background interval. It gives no bound on large amplification, no nonlinear conclusion, and no proof of strong hyperbolicity of the full field equations.

## A consequence for the tensor speed

For the cubic correction f = 2,000,000 X³, F = 1+f and G = 1−5f. The [angular certificate](ANGLE-CERTIFICATE.md) gives a positive definite scaled gradient matrix, so its top-left entry

    A = (ℓG + Ġ)D − G Ḋ − F D²

is positive. At any D zero the derivative Ḋ is positive. Thus G < 0 there. At any G zero, A = D(Ġ−FD) > 0. Hence D cannot vanish there and Ġ has the sign of D.

The [interval check](crossing-order.txt) finds G > 0.99 at entry and exit, G < −1 at the bounce, and D < 0 at the bounce for every direction. Fix any comoving direction. All G zeros before its unique D crossing must be downward, and all later ones upward. There is therefore exactly one of each. Since G is independent of direction, **every directional D crossing lies between the same two G zeros**. For positive shear D increases with sin²θ, so perpendicular propagation crosses first and axial propagation last.

| Event | Approximate φ at the central seed |
|---|---:|
| G decreases through zero | −0.00711657 |
| Volume bounce | 0 |
| Perpendicular D zero | 0.00075806 |
| Axial D zero | 0.00209096 |
| G increases through zero | 0.07653965 |

The ordering follows from inequalities. The decimal positions are numerical estimates. The odd tensor has squared speed F > 1 everywhere on this interval of evolution because X > 0. More sharply, **F > 6/5 between the G zeros**, including the entire directional crossing band. This exceeds the light cone of the metric in the action. A claim about causality or a UV completion would require additional physics.

Earlier isotropic beyond-Horndeski work already treats regular gamma crossing and a related pair of zeros in [Mironov, Rubakov and Volkova, pp. 8 and 12](https://arxiv.org/pdf/1807.08361#page=8). The [earlier project calculation](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/OBLIQUE-STABILITY.md) already used the joint solve and identified C as the lapse criterion. The additions here are the explicit block identity and its application with the interval certificate. Priority remains open.

## Checks

Run in this directory with the [Python dependencies](../axial-expansion-bracket/requirements.txt). For the numerical comparison first extract the pinned code as in the [angular replay](ANGLE.md).

    python -B canonical_block.py
    OPENBLAS_NUM_THREADS=1 python -B canonical_block.py angle-source
    python -B crossing_order.py

There are 140 local comparisons at seven incoming angles, four ratios of incoming physical wavenumber to absolute Hubble rate (0.05, 0.5, 5, 50), and five locations including the numerically located zero and its two flanks. The maximum relative infinity-norm differences were 5.16 × 10⁻¹⁴ for the generator and 1.11 × 10⁻¹² for auxiliary reconstruction. These are algebra checks. They do not measure integrated gain or establish that the chosen frequencies are below an effective cutoff.

Claude Sonnet 5.5 confirmed the auxiliary determinant and the conditional finite-mode argument from supplied code. It did not independently derive the joint determinant. The symbolic and direct numerical checks share conventions and require external review.
