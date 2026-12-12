# How far does the contrast between the two preparations extend?

For the kinetic (K) and expansion (E) preparations at phase 0.6128801228754006, the instantaneous Euclidean exit ratios differ by

    Q_E − Q_K = 0.14345798 σ + 0.00130111 σ² + higher orders,   σ = ε².

The linear coefficient follows from the [fifth-order calculation](RESTART.md). The quadratic coefficient depends on how the histories are extended. **A single free sixth-order scalar momentum can erase the quadratic coefficient while preserving the linear one.** This test concerns the difference. It leaves the individual quadratic coefficients and the range of validity at finite amplitude unknown.

## What is fixed

Construct both [matched states](EARLY.md) at the contracting cut. The scalar mode-four momentum difference E minus K at order four is −1.59576424 × 10⁻⁵ in dimensionless units. All lower orders agree between alternatives. Set the remaining fifth-order tensor differences (modes one and five) and the sixth-order scalar differences (modes two and four) to zero at that cut. Match the mode-three curvature and scaled derivative through seventh order by choosing the seventh-order tensor pair. Propagate from the cut to the reference exit using the [difference equations](SEVENTH.md). This specifies a local extension at the cut. We have not imposed sixth-order kinetic or expansion matching to the carried history, or repeated the early backward integration at seventh order.

## Why the difference is accessible

After dividing by ε³, write the carried pair as c + σu + … and the two gaps from it as d + σv + … (K) and d + σw + … (E). Let z be the E minus K difference in the second-order coefficients of those gaps. Put

    R(a,b) = (a·b)/(a·a)
    T(a,b) = ((b·b)/(a·a) − R(a,b)²)/2
    q = |d|/|c|
    A = q R(d,w−v)
    B = q R(d,z) + q [T(d,w)−T(d,v)] − A R(c,u).

Expanding the two norms and the reciprocal gives Aσ + Bσ². The common seventh-order numerator term cancels. The common seventh-order denominator multiplies a vanishing gap between the zeroth-order ratios. The three contributions to B are approximately +0.00164093, −1.14 × 10⁻¹³ and −0.00033982. Dropping the denominator correction would overstate B.

A shift of the sixth-order mode-four momentum difference by λ times the fourth-order difference produces λ(w−v) in z after rematching. This follows by raising the order of the same linear response by two powers of ε. Thus B changes by λA. With λ = −B/A the required dimensionless shift is about +1.4473 × 10⁻⁷. This is an adjustable initial datum, not a prediction of the physical preparation.

## Replay

From this directory with the repository history and the same dependencies as [the quintic run](QUINTIC.md), use an existing scratch directory.

    for n in 16 32; do DIFF_GRID=$n python quintic.py "$HOME/Code" contrast; done

[Recorded outputs](exit-contrast.txt) · [Coefficient and cancellation tests](exit_contrast.py). DOP853 and Radau separately evolve the three fifth-order states and the seventh-order difference. Check the differential fifth-order pair against direct subtraction, the norm expansion against symmetric differences with two choices of common coefficients, and the predicted null by reintegration. These checks share a reduced model and background. They do not bound omitted orders or demonstrate a cosmological signal.
