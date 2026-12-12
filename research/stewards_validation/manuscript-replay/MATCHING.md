# Which features of the incoming wave must be controlled?

Matching two more scalar quantities at the initial time removes the four free scalar coefficients from the [earlier test](MODES.md). The answer then depends on control of the incoming tensor wave. In four numerical cases, freeing the fifth harmonic alone leaves a seventh-order difference at two fitted times. Freeing the fundamental as well nearly erases that coefficient. **The fifth-order difference survives every fit.**

![For each phase and lower condition, the residual drops from above 10⁻⁵ to above 10⁻⁸ with mode five free and below 3 × 10⁻¹⁴ with both modes free. It exceeds 2 × 10⁻⁹ at the unused event B.](matching.png)

## An additional physical condition

Keep the [original early preparation](FORWARD.md) and the [joint fourth-order adjustment](FREE.md). On the early slice additionally require equality between the alternatives of the order-six coefficients of transverse area and scalar kinetic ratio in harmonics two and four. This is one testable choice of initial data. Lower-order matching does not require it. We do not equate the full fields, their spatial averages or the sixth harmonic.

Write σ = ε². The common order-σ coefficient of the log area is h − E and that of the lapse is a. Let H, H₆ denote the order-σ² and order-σ³ differences in log area in the retained modes, and β, β₆ the corresponding lapse differences. Expand the area exponential and the kinetic ratio N⁻². The order-σ³ differences projected onto each selected harmonic are

    area       H₆ + (h − E) H
    kinetic    −2β₆ + 6aβ.

The [early initializer](forward_data.py) explicitly checks x[6] = Z = 0 and x[16] = W₄ = 0 at field −0.16. Z can evolve away from zero at a later cut. Thus any omitted homogeneous order-four log-area difference could only contribute to the mean in the product with h − E. The order-four homogeneous lapse difference is zero for these common lower data and common homogeneous preparation. At order six omitted mean and mode six enter linearly and project out. The [implementation](seventh.py) also extracts both coefficients directly with 32 complex samples of σ before projection.

For each n in {2,4}, choose the sixth-order scalar coordinate z and momentum p. The two rows above have derivatives (2, 0) and (∗, −2 D unit / C) with respect to (z,p) by the frozen constraint response. The nonlinear sources include fifth-order tensor data. They are fixed when solving for the sixth-order scalar pair and recomputed for each tensor trial. Each block has determinant −4 D unit / C. For these inputs the four conditions uniquely fix the four scalar data **given the tensor data**. These constraints allow nonzero momenta even when the coordinates vanish.

## What remains free

Allow fifth-order initial tensor coordinate and momentum differences at harmonics one and five. Both are orthogonal to the third harmonic at order five. At order seven they couple to the common second harmonic and also change the scalar sources. For every trial solve the scalar conditions again and rematch the initial third harmonic and its slope through order seven. Use the affine response of these differences to fit the two-component D₇ at the original cut A and exit C. Reintegrate the chosen data and evaluate them at the unused intermediate event B. B was selected in earlier work and is a diagnostic within this model.

| Phase | Second order | Both fixed, AC | Only five free, AC | Both free, AC | Both free, B |
| --- | --- | ---: | ---: | ---: | ---: |
| 2.30 | kinetic | 1.05e−4 | 6.53e−8 | 9.84e−15 | 8.80e−9 |
| 2.30 | expansion | 1.31e−5 | 1.23e−8 | 7.09e−16 | 2.30e−9 |
| 0.61288… | kinetic | 1.15e−3 | 5.71e−7 | 1.92e−14 | 1.31e−6 |
| 0.61288… | expansion | 1.27e−5 | 1.15e−8 | 2.66e−16 | 3.67e−9 |

The table gives Euclidean norms from DOP853. Radau independently refits each case with twice the spatial samples. Both methods give the same ordering. The two-column fit has condition number below 94. The four-column AC fits reach 3.83 billion, so their tiny residuals do not establish exact zeros. Fitting all three events together reduces the largest ABC norm to about 1.75e−10. That fit uses a momentum adjustment of magnitude 1.25 in the most sensitive case. No smallness prior was imposed.

The AC fit with four free data is a square solve. Its unused B residual of 2.30e−9 to 1.31e−6 is the more informative check. Holding the initial linear phase fixed still allows fifth-order changes to its fundamental. Those can change the wave energy at order six. A specific calibration already gives the restricted fit above. In the [incoming convention](forward_data.py) let u = (A, p/scale) be the nonzero linear fundamental and d its fifth-order difference in the same units. The cubic fundamental is common. Equality of the squared canonical radius through order six requires u · d = 0. Equality of phase through relative order four requires det(u,d) = 0. These two rows have determinant ‖u‖², forcing d = 0. Thus the column with only harmonic five free applies exactly to this canonical calibration. Its radius need not coincide with a nonlinear physical energy. The [geometric test](GEOMETRIC.md) instead fixes the transverse log length ratio and the difference of normal expansion rates. Physical energy calibration remains open. These results are conditional series coefficients, with no finite-amplitude bound or assertion of astronomical detectability.

## Reproduction

Use the [seventh-order setup](SEVENTH.md) in this directory.

    DIFF_GRID=16 python -B forward_data.py early-run/bigbounce-review early-run seventh DOP853 physical > early-run/physical16
    DIFF_GRID=32 python -B forward_data.py early-run/bigbounce-review early-run seventh Radau physical > early-run/physical32
    cat early-run/physical{16,32} | cmp - matching.txt
    python -B check_matching.py
    python -B plot_matching.py

[Fit code](sixth_match.py) · [Checks](check_matching.py) · [Figure](plot_matching.py). The [rows](matching.txt) list solver, grid, phase, lower condition, fit, scalar condition number, tensor rank and condition number, original and final target norms, final B norm, maximum affine error, maximum scalar mismatch, four original scalar data, four tensor adjustments and four final scalar data. The fifth label restricts the AC adjustment to harmonic five. Coordinates precede momenta in ascending harmonic order. Byte equality assumes matching environments.
