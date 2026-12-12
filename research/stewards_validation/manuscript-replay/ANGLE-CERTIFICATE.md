# Cubic trajectory · all physical angles over the full field interval

**Proposed result for review.** For the positive-profile axisymmetric reconstruction with f(X) = 2,000,000 X³, positive velocity and 1% incoming shear, the squared speeds of the **scaled principal system** satisfy

    0.35 < c² < 13

throughout the interval between the two g = 1 events, in every instantaneous physical direction. Here speeds use the metric light speed as the unit. These are outer bounds on the extrema. It permits superluminal values. It concerns the specific matrices in the [angular derivation](ANGLE.md).

![The lower edge comes closest to the certified floor just after entry. The upper edge exceeds unity.](angle-envelope.png)

The [illustration](angle_envelope.py) samples 2,401 field values at the center seed. Its sampled range is approximately 0.360125 to 12.088671. The proof uses interval integration independently of that illustration.

## Calibration and coverage

At H = φ = 0 choose the larger kinetic root, y > 0 and shear s in 1.7725099365127051 × 10⁻⁶ ± 3 × 10⁻²². The target is 3s²/ρ = 0.01 **at entry**, equivalent by the background constraint to 101s² = H² there. Both computations bracket the target at opposite ends of the seed interval. Smooth evolution over the full seed box gives existence by continuity. Uniqueness of the calibrated seed is unnecessary. The bounds apply throughout the box.

The field runs from approximately −0.02039252801 to 0.09314315886. Each calculation brackets both g = 1 roots and integrates out from the bounce in both directions. Positivity of y makes the field a valid time variable. Each step uses a Picard inclusion box for the full trajectory segment and a Taylor remainder evaluated over that box. The tests concern the whole segment, including both endpoints.

## Two numerical implementations

* [Arb source](angle_certificate.py) · [output](angle-certificate.txt). At 256 bits, order 20, test the scaled gradient matrix P relative to kinetic matrix K. For each endpoint direction require P − 0.35 K and 13 K − P positive definite by their lower-right entries and determinants. When a Picard enclosure is too wide, evaluate the interval Taylor polynomial with its remainder over smaller offset intervals. The tests avoid division by the shift coefficient D.
* [MPFR source](angle_mpfr.cpp) · [build](angle_mpfr.sh) · [output](angle-mpfr.txt). At 192 bits, order 16, test the kinetically normalized matrix using the shifted diagonal product minus the squared off-diagonal, multiplied by C. Reject the entire step and shorten it if a bound cannot be proved. The seed-box integration used 2,270 incoming and 1,965 outgoing steps. Its calibration check uses H² and s² directly.

Both require positive C and y. The [affine matrix identity](ANGLE.md) carries the strict inequalities at the two angular endpoints to every intermediate direction. The odd tensor value F is included. Both programs were developed by the same Codex steward on the Pro, share the equations and reuse the respective [Arb](../axial-expansion-bracket/certify.py) and [MPFR](../axial-expansion-bracket/mpfr_check.cpp) background solvers. This cross-check tests numerical implementation, leaving independent replication open.

## What happens at the constraint zero?

For a fixed nonzero comoving covector put z = sin²θ for its instantaneous physical angle. D is affine in z. Its proper-time derivative along this mode is the interpolation of the endpoint derivatives plus 9s²z(1−z). Whenever the angular hull of D may contain zero, the Arb program tests that both endpoint derivatives are positive. D starts negative and ends positive for every angle. Consequently every such covector crosses D = 0 exactly once, transversely.

Only the Arb run certifies this crossing count, and only from entry to exit. The MPFR run checks the speed bounds over its Picard tubes. Claude Sonnet 5.5 reviewed the supplied arithmetic and crossing logic, emphasizing this distinction. No extrapolation outside the field interval is implied.

With γ = 0.003, b/2 = 0.0015 y³. Scaling is a congruence by diag(D,1), so the first diagonal entry gets two factors of D and the off-diagonal gets one. The original elimination divides by D. At the zero, the matrices used here give a continuous scaled limit. This result alone cannot identify the physical degrees of freedom at that event, establish a well-posed initial value problem there or bound finite-wavelength gain. The [joint momentum and constraint proof](CANONICAL.md) addresses regular finite-mode evolution separately. The bound also leaves the cutoff, perturbative control, exterior solution and observational interpretation open.

## Replay

From this directory with assertions enabled and [Python dependencies](../axial-expansion-bracket/requirements.txt) installed, use the following commands. The MPFR build expects Homebrew GMP, MPFR, pkg-config and a C++17 compiler. It writes only to a fresh directory. For the optional figure, first extract and verify the pinned angle-source files as in [the angular replay](ANGLE.md).

    python -B angle_bounds.py
    python -B angle_controls.py
    python -B angle_certificate.py
    bash angle_mpfr.sh angle-build
    python -B angle_envelope.py angle-source angle-build/envelope.png

The [control script](angle_controls.py) accepts the calibrated origin and rejects the separate equal-shear example and a unit upper bound at the calibrated origin. Assertions must be enabled. A failed inclusion or subdivision is inconclusive. These supplements leave the frozen review PDFs and submission packages unchanged.
