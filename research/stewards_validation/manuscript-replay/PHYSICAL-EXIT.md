# Matching to the carried history through sixth order

For the selected Table III phase the seventh-order truncated kinetic ratio stays below its cubic limit and the expansion ratio stays above it. This holds for every interpolation tested analytically below, for 0 < ε ≤ 0.2. **The quadratic coefficient of the difference changes sign** between the endpoints. Its sign is therefore a poor summary of the actual ordering in these truncated models.

| Sixth-order prescription | K quadratic | E quadratic | E minus K quadratic | K at ε = 0.2 | E at ε = 0.2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Copy carried canonical pairs](ABSOLUTE-EXIT.md) | −0.392895 | −0.391594 | +0.001301 | 2.082642 | 2.088380 |
| Match each alternative to carried fields | −0.450791 | −0.474106 | −0.023314 | 2.082549 | 2.088248 |

Quadratic means the coefficient of s² in Q for s = ε². The last columns evaluate ratios of the truncated exit pairs. Q(0) ≈ 2.084395. These are numerical model calculations, with no full nonlinear remainder or observational interpretation.

## A different constraint

The [pairwise test](EXIT-CONTRAST.md) equated sixth-order coefficients between alternatives. Here K matches the carried area and kinetic ratio and E matches the carried area and expansion. Only the sixth-order coefficients in scalar modes two and four are newly constrained. Lower orders remain as in Table III. In particular the order-two scalar pairs still differ from the carried pair. The full fields are not required to agree.

Take the sixth-order area coefficient from exp(w−e) and the kinetic ratio from the inverse squared lapse. For expansion use the volume rate minus shift divergence and advection, divided by lapse. The code compares the series to complex contour extraction. At fixed lower orders the two area coefficients have warp derivative 2. The remaining two momenta use the same respective slopes as at fourth order. Rematch third-harmonic curvature and its scaled slope through seventh order. The small expansion slope makes target precision important.

Starting with these data at the cut, integrate each alternative back to the early field event and then forward in one uninterrupted solve to the exit. Exchange DOP853 and Radau between the two legs, then reverse the assignment with a finer tensor grid. The largest returned sixth-order field discrepancy is below 1.3 × 10⁻¹⁸ and the seventh-order pair discrepancy below 3.2 × 10⁻¹⁹ in the adopted units. The lower-order pair check uses 10⁻¹² absolute tolerance. Each seventh-order exit agrees with a separate [linear response](sixth_modes.py) applied to the change in the four cut data. This is a numerical consistency check in the same model.

## Uniform interpolation test

Fix the reference row C, the common lower-order data and the clock. For each alternative independently interpolate its four sixth-order cut data between the two prescriptions. The sixth-order forcing is fixed by lower orders. The seventh-order evolution and curvature rematch are affine in those four data. Consequently the seventh-order exit coefficient lies on the segment joining the two endpoint coefficients. Intermediate choices need not satisfy either endpoint rule.

Let Y be the joint pair of rows through quintic order after removing ε³. Let s²Z be the seventh-order contribution. The endpoint norms of Z are below R = 1.71 × 10⁻⁶, so convexity gives the same bound throughout. For S = 0.04, ‖Y‖ < M = 5.2 × 10⁻⁵. Use the signed quadratic form F from the [absolute check](ABSOLUTE-EXIT.md), positive on the intended side. F(Y)/s is affine in s. Its minima exceed 4.57 × 10⁻¹¹ and 1.57 × 10⁻¹⁰ respectively. The form has operator norm below 4. Thus

    |F(Y+s²Z) − F(Y)| / s ≤ 4(2M + S²R) S R < 2.85 × 10⁻¹¹.

Both lower bounds exceed this penalty. The carried norm stays positive. This rational calculation holds for the printed centers. It uses the canonical run for all shared coefficients, after checking that the two replays differ by less than 10⁻¹³ in those lower orders. It does not enclose solver errors, certify arbitrary preparations or constrain ninth and later orders.

## Replay

From this directory with the [original dependencies](QUINTIC.md) and repository history, run

    python quintic.py "$HOME/Code" physical
    python absolute_sign.py physical
    python exit_family.py

[Physical replay](physical_exit.py) · [Exit rows](physical-exit.txt) · [Cut checks](physical-cut.txt) · [Interpolation check](exit_family.py). Standard output uses the [previous format](ABSOLUTE-EXIT.md). Standard error lists the four cut changes, the four early scalar and two early tensor data, then the two maximum residuals. The sign check verifies the reported coefficients on their raw cubic rows before fixing the common cubic center. The two alternatives differ numerically there by less than 4 × 10⁻¹⁶.
