# Can two curvature-matched waves have identical incoming strain and shear?

**Usually within this family, but the matching equations lose rank at a particular phase.** The freedom to minimize a later discrepancy largely disappears when we require identical incoming tensor strain and normal shear through fifth order. In the four cases tested the fifth-order discrepancy at two later events increases by a factor of about 250 or 3,895 relative to the fit that used those events. The factor depends on the phase. This is a sensitivity to the preparation of a wave in the axial model. It is neither an observed signal nor a gain in physical energy.

![Equal strain and shear increases the fifth-order residual by a factor of 3,895 at phase 2.30 and 250 at phase 0.61, for both lower conditions.](geometric.png)

## Which quantities are held equal?

Keep the early uniform-field slice, transverse generators, reflection origin and proper axial phase fixed as in the [forward experiment](FORWARD.md). The two transverse log lengths contain the common warp plus and minus the tensor t. Use half their log ratio for strain. Use half the difference of their rates along the field normal for shear, up to the overall convention for extrinsic curvature. In the frozen action's normalization,

    strain = t
    shear  = (∂τ t − S ∂x t) / N = exp(−W) U

where τ is the coordinate time chosen to equal proper time on the unperturbed background only, S the phase shift, N the lapse, W the log volume perturbation and U the tensor momentum per background volume with the wave amplitude restored. The shift and lapse cancel in this momentum expression. The volume factor remains. Neither quantity here is a detector response.

Write A and v for the linear fundamental and its velocity. The two preparations share all lower data through cubic order. Let W₂, W₄ be their fourth-order transverse warp differences, r₂, r₄ their corresponding scalar momentum differences, and bₘ, pₘ the fifth-order tensor coordinate and momentum differences. The fourth-order homogeneous difference vanishes in this family. Let u denote the fixed momentum unit divided by the background volume. Since W = 2ζ + E and the axial warp E is homogeneous, the fourth-order log volume difference is **2W₂ cos(2x) + 2W₄ cos(4x)**. Each product with cos x contributes a factor 1/2, cancelling the factor 2. Projecting the product of the volume difference with v cos x gives the fifth-order shear differences

    mode 1     u p₁ − v W₂
    mode 3     u p₃ − v (W₂ + W₄)
    mode 5     u p₅ − v W₄.

Equal strain sets the relevant bₘ to zero. This explains why setting the canonical fundamental momentum difference to zero in the [previous test](MATCHING.md) generally leaves unequal shear.

## Two different tests

**Fundamental only.** Keep the earlier fourth-order AC fit and its third-harmonic curvature match. Equalize strain and shear at mode one, keep the sixth-order area and kinetic conditions, and allow mode five to minimize D₇ at A and C. The residual norms range from 5.30 × 10⁻⁹ to 5.68 × 10⁻⁷. The initial third-harmonic strain and shear still differ in all four cases. This test cannot claim full tensor matching.

**All retained odd harmonics through fifth order.** Start again without fitting a later event. Equal mode-four area gives W₄ = 0. Equal mode-three strain and curvature imply 9b₃ + 2A(W₂ − 2W₄) = 0. Thus for A ≠ 0 we need W₂ = 0. All three shear matches now require p₁ = p₃ = p₅ = 0. The fourth-order mode-four prescription supplies r₄. The remaining curvature slope equation determines r₂ when its coefficient is nonzero. No sixth-order choice enters this fifth-order test.

Using D, B, C, F and q from the frozen scalar response, set J = 1 + (D − B)D/C. At zero warp difference the lapse, warp rate and shift divergence differences at harmonic n are respectively D u rₙ/C, D² u rₙ/C and J u rₙ. The shift term in the third tensor rate contributes A J u (r₂/4 − r₄/8). Including lapse and warp rates gives a scaled curvature slope difference g₂ r₂ + g₄ r₄ with

    g₂ = u [9vD/(2C) + A (9J/4 + 2D²/C)] / (3√(Fq))
    g₄ = u [9vD/(2C) − A (9J/8 + 4D²/C)] / (3√(Fq)).

The implementation checks these expressions against direct spatial projection and rebuilds the initial data using the original curvature matching routine.

| Phase | Second order | Earlier fitted ‖D₅‖ | Equal strain and shear ‖D₅‖ |
| --- | --- | ---: | ---: |
| 2.30 | kinetic | 7.297e−8 | 2.842e−4 |
| 2.30 | expansion | 1.421e−8 | 5.536e−5 |
| 0.61288… | kinetic | 1.572e−6 | 3.936e−4 |
| 0.61288… | expansion | 2.282e−8 | 5.713e−6 |

Norms combine curvature and scaled slope at the original cut A and exit C, with the same weights as the earlier work. The two prescriptions at each phase are related through the linear difference equations. The repeated ratio is not independent replication.

## Exceptional phases

The incoming ellipse makes g₂ a sinusoid. Solve for its zero modulo π using its values at 0 and π/2. Near **2.15187864 radians**, A ≈ 0.02155 and g₄ ≈ −0.02984. The remaining term g₄ r₄ is approximately +8.015e−6 or −3.786e−7 for the two lower prescriptions. When g₂ vanishes and this term is nonzero no finite r₂ solves the slope condition. On either side, r₂ = −g₄ r₄/g₂ becomes large and reverses sign.

| Offset in radians | Kinetic r₂ | Expansion r₂ |
| --- | ---: | ---: |
| −0.000010 | −0.886 | +0.0419 |
| −0.000001 | −8.85 | +0.418 |
| +0.000001 | +8.85 | −0.418 |
| +0.000010 | +0.884 | −0.0417 |

This is a failure of the specified matching procedure. The underlying evolution equations need not be singular. Large coefficients also make a fixed-amplitude interpretation unsafe. The separate node A = 0 near 2.17355411 radians removes the inference W₂ = 0 and requires its own treatment. The quoted locations are numerical estimates on the frozen background. No certified enclosures are claimed. The [six-background check](PHASE-FAMILY.md) derives the compatibility criterion and shows that the failure occurs on the incoming slice alone. Keep this in the supplement.

## Reproduce

Use the [existing setup](SEVENTH.md) and the extracted kit. Run from this directory.

    for mode in shear geometric exceptional; do
      DIFF_GRID=16 python -B forward_data.py early-run/bigbounce-review early-run seventh DOP853 "$mode" > "early-run/$mode-16"
      DIFF_GRID=32 python -B forward_data.py early-run/bigbounce-review early-run seventh Radau "$mode" > "early-run/$mode-32"
    done
    cat early-run/shear-{16,32} | cmp - shear-results.txt
    cat early-run/geometric-{16,32} | cmp - geometric-results.txt
    cat early-run/exceptional-{16,32} | cmp - geometric-phases.txt
    python -B check_geometric.py
    python -B plot_geometric.py

[Equations](seventh.py) · [Restricted fits](sixth_match.py) · [Checks](check_geometric.py). Byte comparison assumes matching environments. Both integrations share background inputs and equations. The exceptional phase calculation uses spatial projection only.

* [Shear rows](shear-results.txt) give solver, grid, phase, prescription, fit, two imposed momentum differences, incoming third strain and shear differences (shear divided by u), rank, condition, fixed and fitted norms, B norm, affine error, scalar mismatch, mode-five step and original and final scalar pairs.
* [Geometric rows](geometric-results.txt) give solver, grid, phase, prescription, A, r₄, g₂, r₂, initial mismatch, previous and new AC norms and D₅ components at A, B and C.
* [Phase rows](geometric-phases.txt) give kind, angle, prescription, A (offset for nearby trials), g₂, g₄, r₄ and slope offset (r₂ for nearby trials). The first twelve rows use 16 spatial samples and the next twelve use 32.
