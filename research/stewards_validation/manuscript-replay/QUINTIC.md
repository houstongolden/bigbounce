# The cubic ratio does not select the sign of its first correction

Keep the [same early wave, reference restart, field clock and measurement windows](SLICE-PAIR.md). Write σ = ε² for squared wave amplitude. With the convention below, changing just the early fourth-harmonic scalar momentum P₄ leaves the cubic ratio Q unchanged but reverses the slope of Q with respect to σ at zero. The sign changes for the reference instant and all five tested windows.

| Field half-width | Q at σ = 0 | Slope at P₄ = −0.01 | Slope at 0 | Slope at +0.01 |
| --- | --- | --- | --- | --- |
| Instant | 2.0844 | −2.838 | −0.422 | +1.995 |
| 0.0001 | 1.9788 | −15.145 | −0.417 | +14.311 |
| 0.0005 | 1.2440 | −54.636 | −0.328 | +53.980 |
| 0.001 | 0.9798 | −55.246 | −0.282 | +54.681 |
| 0.005 | 0.8361 | −62.186 | −0.276 | +61.635 |
| 0.01 | 0.7988 | −61.019 | −0.269 | +60.482 |

These are local derivatives for specified formal preparations. They give no finite-amplitude crossing, preferred initial condition, probability or physical cutoff. A change of sign in the derivative does not change which side of unity the cubic ratio occupies.

## Dynamics

Use the [axial Routhian and fourth-order scalar boundary convention](https://github.com/houstongolden/bigbounce/blob/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence/FOURTH.md). Divide the tensor, its phase derivative T and its canonical momentum per background volume U by ε as in that derivation. The tensor velocity and flux from the partial Legendre transform are

    velocity = N exp(−W) U + S T
    flux = q exp(W−2E) [N + (F−1) N⁻⁵] T + S U.

The time derivative of the canonical momentum density equals background volume times the phase derivative of flux. Consequently the third cosine rate for the momentum divided by the fixed momentum unit is 6 times the third sine average of flux divided by the local momentum unit. This includes the evolving volume.

Set N = 1 + σα + σ²β and W = σh + σ²H₄. Write r = h − 2E₂ where E₂ is the homogeneous order-two axial warp. In the third harmonic the order-σ² coefficients multiplying the leading U and qT are respectively

    β − H₄ + h²/2 − αh
    F(H₄ + r²/2) + G(β + αr) + 15(F−1)α²,    G = 6−5F.

The [implementation](quintic.py) includes the products of first-order coefficients with cubic fields and both shift contributions. Fourth-order homogeneous terms times the fundamental project only onto mode one. Other fifth-order tensor modes do not mix linearly into mode three. Scalar modes two and four are evolved with their forced lapse and shift constraints. The curvature coefficient is [9b₃ + 2Za₁ + 2AW₂ − 4AW₄](https://github.com/houstongolden/bigbounce/blob/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence/FIFTH.md). Differentiate the products before scaling by the background frequency.

## Preparation and readout

At the early slice all higher-order data vanish except the specified dimensionless P₄. At restart carry the fourth-order scalar coordinates and momenta into both branches. In the matched branch clear the second-order scalar pair, match curvature and slope at cubic order as before, then adjust b₃ and its momentum to match both fifth-order values. The coefficient of b₃ is 9. After fixing it, the scaled slope depends on its dimensionless momentum with coefficient 9 times the local momentum unit divided by the third harmonic frequency. Neither step divides by the measured curvature.

Let C,M be the cubic outputs and U₅,V₅ their fifth-order corrections. Using the background proper-time measure and the same fixed frequency convention, the slope is

    Q′(0) = Q(0) [ ⟨M−C,V₅−U₅⟩ / ‖M−C‖² − ⟨C,U₅⟩ / ‖C‖² ].

The fifth-order outputs depend affinely on P₄ because the lower orders are fixed and the new equations and matching are linear in the new variables. The derivative therefore also depends affinely on P₄. At zero input the joint fifth-order norm at the reference instant is about 1.4263 × 10⁻⁵, roughly 1,868 times the [single product contribution](MARGIN.md). At half-width 0.001 it is 1.4603 × 10⁻⁵. The old bound for that one product cannot be used for the sum. Controlling all subsequent orders, changing the clock or imposing another prescription for the incoming momenta requires additional analysis.

## Replay

Use the [slice test environment](SLICE-PAIR.md) with commit e97a5ee4ccb70d3f9ec96777b2852219bd77484f available to Git. From this directory run `python quintic.py .`. The script extracts only the pinned paper dependencies and clock calculations into a temporary directory. [Recorded output](quintic.txt) includes both solvers for all three momenta.

DOP853 and Radau use 24 and 32 Gauss–Legendre nodes per panel respectively. The script tests agreement, matching, signed slopes and affine dependence. At the cut, bounce and reference exit on both branches, a 32-point complex contour in σ extracts the nonlinear velocity and flux coefficients for comparison with the explicit expansion. This check adds arbitrary homogeneous fourth-order fields to test the selection rule. Both solvers share the same equations and background. A second Astra context checked the algebra from the reduced action. Neither test establishes the full underlying theory or substitutes for independent refereeing.
