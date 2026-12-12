# Which origin crossings survive the kinetic test?

**Every regular turnaround with nonzero scalar velocity in the [origin classification](ORIGIN.md) has a negative kinetic direction.** This holds for the positive-profile reconstruction on the specific φ = H = 0 slice, for diagonal Bianchi I and the ADM action in the [axial review draft](axial-review.pdf). The equal-shear example therefore cannot establish two healthy alternatives. A positive kinetic test alone cannot certify a viable bounce.

[Symbolic calculation and finite differences](branch_kinetics.py) · [Output](branch-kinetics.txt) · [Background reduction](COVARIANT.md)

## Derive the sign from perturbations

Choose a nonzero Fourier mode along a principal axis. Denote the transverse expansion rates by p ± t and the longitudinal rate by ℓ. In uniform-field gauge fix the longitudinal spatial metric perturbation to zero. The transverse log scale perturbations have velocities u ± v. Let α be the lapse perturbation and ξ the longitudinal shift divergence. Reflection symmetry separates the diagonal sector. It suffices to exhibit a negative direction here.

For the velocity Hessian we can set the spatial metric perturbations themselves to zero at the instant of evaluation. Terms linear in velocities and proportional to a spatial perturbation do not contribute. With lapse n = 1 + α and b = γy³, put h = (p+t+u+v, p−t+u−v, ℓ−ξ). Up to terms without second derivatives in these four variables, the integrand per background volume is

    [−Σᵢ<ⱼ hᵢhⱼ + (1−g)X]/n + βX²/n³ + b Σᵢhᵢ/(3n³).

Here X = y²/2 denotes the background value. The potential is linear in n. The spatial curvature term contributes no velocity Hessian. In the quadratic part ξ multiplies 2(u−Dα), with D = p−b/2. For D ≠ 0, eliminating the shift constraint gives the quadratic velocity terms

    (v−tu/D)² + C u²/D²
    C = X(1−g+6βX) + 3Hb + 3b²/4.

The first square is positive in the tensor direction. At H = 0 the three directional values of D cannot all vanish for y ≠ 0. Their sum is −3b/2. Thus at least one principal axis provides this test, without dividing by zero. No conclusion here uses uniform-field gauge at y = 0.

Write E for the **background** determinant called D in the origin table. On this slice C = XE/2. Negative E gives a negative kinetic direction by taking v = tu/D. The sign test follows from the constrained action, independently of any interpretation of the background acceleration equations. All turnaround intervals and both tangencies at nonzero velocity lie below the positive root d of E. At d itself no finite acceleration solves the background equations.

## The small exception near the double root

The smaller kinetic root can have positive C for d < X < 1/300. In this interval both roots bounce. Completing the square in the shear invariant gives S_max − S = 15(X−1/300)² < 6.001 × 10⁻²¹. This is an absolute width in S, in reduced Planck units.

The exception has a severe scale problem. Throughout d < X ≤ 1/300 the origin equations give |K| < 10⁻⁹, |R| < 0.00012, B < −0.0129 and 0 < E ≤ 1.2 × 10⁻⁹. Inserting these bounds into −(KR+2γXB)/E gives **dH/dt > 210** in reduced Planck units. The script checks the inequalities with rational endpoints. Extrapolating the effective description there would require a justified cutoff. No specific cutoff is assumed here.

## Reversing the field velocity

For the equal-shear example set t = 0, p = H−s, ℓ = H+2s, s > 0. For axial scalar perturbations the draft gives α = (ζ̇−3sζ)/D. Substituting in the gradient terms Fqζ² + 2Gqαζ and integrating by parts with volume U and q proportional to the inverse longitudinal scale factor squared gives

    F = 1+f,  G = F−2X f_X,  A = C/D²
    c_ax² = [D Ġ − G Ḋ + (H+2s)GD − FD²]/C.

The factor H+2s combines d ln(Uq)/dt = H−4s with the shift contribution 6s. At H = 0, Ḋ = Ḣ−3γXẏ. The signs below are instantaneous. Reversing y holds the shear fixed, so this operation differs from reversing time.

| X | Sign of y | Kinetic A | Mixed c_ax² | Cubic c_ax² |
|---|---|---:|---:|---:|
| 1/100000 | + | −2.966 | 1.0020 | 1.0020 |
| 1/100000 | − | −2.966 | 1.0020 | 1.0020 |
| 1997/300000 | + | 1958.63 | 10.7692 | 35.5515 |
| 1997/300000 | − | 1990.01 | −10.7330 | −34.0319 |

The larger root with negative velocity fails the axial gradient test for both polynomials. The positive-velocity example passes these local axial signs but [fails the perpendicular test](ANGLE.md). Its speeds exceed unity in the metric convention. No inference about causality, other directions, the whole evolution or the calibrated 1% trajectory follows.

## Replay and review status

Use the [extracted kit](SEVENTH.md) with SymPy, SciPy and NumPy. Run

    python -B branch_kinetics.py early-run/bigbounce-review

The four-point centered derivative of UqG/D from the frozen background equations agreed with the analytic speed calculation within 4 × 10⁻¹⁰ relative error across eight cases and three step sizes on the development machine. This checks the time differentiation within a shared model. The Hessian calculation uses the draft's ADM action. Independent derivation of the full perturbation action and external review remain open.

Claude Sonnet 5.5 separately checked the origin table and tangencies. Its caution about interpreting the pair physically is warranted. Its suggestion that E is negative for every smaller root misses the narrow interval proved above. That review preceded the present perturbation calculation.
