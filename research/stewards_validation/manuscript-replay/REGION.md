# From a single trajectory to a coefficient region

**The cubic sign result survives simultaneous changes in two curvature coefficients.** Keep the [calibrated background and entry/exit surfaces](ANGLE-CERTIFICATE.md) fixed. For f(X) = aX² + bX³, use b here solely as a polynomial coefficient. The region

    −300 ≤ a ≤ 300,     1,500,000 ≤ b ≤ 2,500,000

has **0.13 < c² < 16** for all scaled squared speeds, every physical angle and the full field interval. The bounds describe this specific linear principal system. They do not establish stability against changes in matter parameters, the shear calibration, nonlinear terms or UV physics.

![Certified coefficient region and transition bracket](coefficient-region.png)

The dark region has the stronger floor. The light extension has a floor of 0.00001. White areas away from the marked path are unclassified. In the right panel, the percentage is the interpolation parameter multiplied by 100. It is neither a percentage change in a single coupling nor a probability. [Figure source](coefficient_plot.py)

## Why the corners suffice

Spatial curvature vanishes on the flat homogeneous slices. Thus the same field, velocity, shear and expansion solve the background equations for all these coefficients. In particular the kinetic matrix, D and the motion of the physical angle do not change. At fixed time and direction,

    F = 1 + aX² + bX³
    G = 1 − 3aX² − 5bX³
    Ġ = −(6aX + 15bX²) Ẋ.

The scaled gradient matrix is affine in (a,b). For each tested upper and lower bound the required positive definite matrices are convex combinations of their values at vertices. Check the matrices themselves, since their determinants need not be affine. The [angular identity](ANGLE.md) then covers all directions. This reasoning also covers the convex hull of the rectangle and any further certified vertex at the weaker common bound.

## A transition on the path between examples

Let t range from zero to one with a = 300(1−t) and b = 600000 + 1400000t. The positive cone argument gives the following conclusions.

* At t = 0.016, the whole interval has 0.00001 < c² < 16. The pure cubic endpoint is inside the rectangle. Hence the same strict inequalities hold from 0.016 to 1.
* At φ = −0.015384 the perpendicular even minimum is below −0.00001 at t = 0 and t = 0.0159. The axial minimum is strictly positive at both, and both D values are strictly negative. All intermediate t inherit axial positivity. For the perpendicular statement, if the matrix shifted by +0.00001 times the kinetic matrix were positive semidefinite at any earlier t, convexity with the positive t = 0.016 endpoint would imply positivity at 0.0159, a contradiction.
* The minimum over the compact time and angle domain is continuous. Consequently the transition to strict positivity lies in **0.0159 < t < 0.0160**. A zero at any t followed by a positive point forces strict positivity in between. Thus the sign boundary on this segment is unique. These tests neither locate the first failing field value at threshold nor prove that perpendicular propagation is the marginal direction there.

## Why the continuous check matters

A preliminary 251-point uniform field scan suggested that a floor of 0.15 might hold. The interval test rejected that attempt near exit. At (a,b) = (−300,1500000), φ = 0.093019, the axial minimum is provably below 0.132. Together with the rectangle certificate this puts the global minimum strictly between 0.13 and 0.132. The revised floor and threshold were selected after exploration.

## Reproduction

From this directory use the dependencies in [the original certificate](ANGLE-CERTIFICATE.md). Assertions must remain enabled. The original certificate establishes the incoming calibration of the common seed box.

    python -B coefficient_region.py
    bash region_mpfr.sh region-build
    python -B coefficient_plot.py

[Arb source](coefficient_region.py) · [Output](coefficient-region.txt). The 256-bit implementation uses 2,467 cells for the rectangle and 14,429 cells for the additional vertex. At fixed witness fields it evaluates an interval Taylor enclosure inside an accepted step. The earlier 0.15 attempt was abandoned once its claim was contradicted. The narrower upper witness of 0.132 is checked by Arb.

[Directed MPFR guard](region_mpfr.cpp) · [Build](region_mpfr.sh) · [Output](region-mpfr.txt). At 192 bits, 40,006 incoming and 3,441 outgoing accepted steps cover the common seed box. The second implementation checks all four corners, the additional vertex and both negative witnesses on enclosing tubes. It shares the equations, calibration and authorship with the Arb test. It does not check the narrower 0.132 witness or constitute external replication.
