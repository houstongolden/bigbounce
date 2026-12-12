# Two matching times can hide a seventh-order difference

The earlier [two-time test](SEVENTH.md) tied the initial fourth harmonic of the sixth-order scalar field across the two prescriptions. Remove that restriction and the seventh-order curvature and slope differences nearly disappear at both fitted events. **The fifth-order difference stays nonzero.** Every additional time sampled outside the three-event fit shows a seventh-order difference in these four examples.

## What changed

Keep the same joint fourth-order fit. Denote the original cut by A, the intermediate field −0.0159 by B and the exit by C. Free the sixth-order differences in the scalar coordinate and momentum at harmonics two and four. Match the early seventh-order tensor pair again. At this order each new scalar difference acts linearly against the tensor fundamental. The sum and difference frequencies are n ± 1, so only n = 2 and 4 reach harmonic three. The homogeneous and sixth harmonics cannot enter by this route.

For the extra response alone the curvature coefficient is 9h + 2a(z₂ − 2z₄), where a is the fundamental tensor amplitude. Differentiate this expression for the slope with the scaling in the earlier test. [The transfer calculation](sixth_modes.py) propagates the four unit columns in harmonic space. It solves for the least-squares adjustment to D₇, then [the full differential evolution](seventh.py) recomputes the result on a spatial grid. Both share background conventions.

## Test against unseen field values

DOP853 values below are Euclidean norms. The first two numeric columns use one fit to A and C. The last two use another fit to A, B and C. The final column takes the **smallest** residual over field values −0.10, −0.05, 0, 0.03 and 0.06.

| Phase | Lower condition | AC fit | B after AC fit | ABC fit | Minimum outside ABC |
| --- | --- | ---: | ---: | ---: | ---: |
| 2.3 | kinetic | 2.88e−15 | 3.36e−9 | 8.41e−14 | 2.27e−9 |
| 2.3 | expansion | 2.87e−16 | 1.24e−9 | 3.11e−14 | 3.64e−10 |
| 0.61288… | kinetic | 3.01e−14 | 1.54e−7 | 3.80e−12 | 4.26e−9 |
| 0.61288… | expansion | 1.77e−16 | 1.82e−10 | 6.69e−15 | 2.50e−10 |

The AC matrices have numerical rank four and condition numbers about 27 million and 555 million in these coordinates. The ABC condition numbers are about 57 thousand and 825 thousand. Treat very small residuals as numerical diagnostics. The fitted coefficients can be sensitive to small perturbations.

Freeze the DOP853 coefficients and replay with Radau on twice the spatial resolution. Across both fits and all eight times, the largest absolute solver difference per D₇ component was 2.23e−14 or less. The smallest D₇ norm over the five additional times exceeded 1.06e−10. Solver agreement does not bound common errors. These times were chosen after inspecting the earlier fit. A new fit including them could move the residual again.

This calculation asks what is possible when both scalar pairs are free. Physical matching conditions at sixth order could restrict them. It cannot establish finite-amplitude separation, an astronomical observable or uniqueness. The [constrained follow-up](MATCHING.md) derives one such subspace and tests the remaining tensor freedom.

## Reproduce

Use the [same extracted kit and environment](SEVENTH.md). Run from this directory.

    for option in extra hold; do
      DIFF_GRID=16 python -B forward_data.py early-run/bigbounce-review early-run seventh DOP853 "$option" > early-run/dop-"$option"
      DIFF_GRID=32 python -B forward_data.py early-run/bigbounce-review early-run seventh Radau "$option" > early-run/radau-"$option"
    done
    cat early-run/{dop,radau}-extra | cmp - modes-fits.txt
    cat early-run/{dop,radau}-hold | cmp - modes-replay.txt
    python -B check_modes.py

[Fit rows](modes-fits.txt) give solver, phase, prescription, fit, rank, condition number, four adjustments, target norm before and after fitting, B norm and maximum transfer prediction error. [Replay rows](modes-replay.txt) use the stored DOP853 adjustments for both solvers and give solver, phase, prescription, fit, field, both D₇ components, D₅ norm and unadjusted D₇ norm. Byte comparisons assume the original toolchain. [Checks](check_modes.py) include direct Fourier projections.
