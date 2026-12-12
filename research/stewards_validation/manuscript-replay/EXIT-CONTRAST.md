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

## Matching physical coefficients instead

Keep the original lower orders, including the distinct fourth-order rules. At the cut set the E minus K **sixth-order coefficients only** of area and a second field to zero in both modes two and four. These are new, pairwise conditions. They do not require equal full fields or extend each alternative's own fourth-order rule against the carried state.

| Sixth-order quantities held equal | Change in B | B | Distance to B = 0 |
| --- | ---: | ---: | ---: |
| Canonical scalar pairs | 0 | +0.00130111 | — |
| Area and kinetic ratio | −0.00146310 | −0.000161987 | 2.00 × 10⁻¹⁰ |
| Area and expansion | −0.00173474 | −0.000433624 | 5.24 × 10⁻¹³ |

Both choices reverse the correction, while preserving A. The reversal concerns the curvature of the contrast as a function of σ. It implies no reversal of the leading contrast at small positive σ.

For the expansion check write the volume expansion as J/N, where J is the time derivative of log volume minus shift advection and shift divergence. With a the common second-order lapse, β and β₆ the fourth- and sixth-order lapse differences, and Δ denoting E minus K, the sixth-order expansion difference is

    ΔJ₆ − a ΔJ₄ − β J₂ + (2aβ − β₆) J₀.

The kinetic ratio difference at that order is −2β₆ + 6aβ. The code also extracts both coefficients from complex samples of the unexpanded local functions before projecting onto the two modes. Common higher-order fields cancel from these differences.

At this cut the area difference already vanishes with zero sixth-order warp. Varying the two momenta changes the two remaining targets by a common scalar slope times the identity. We checked this direct solution against the full four-variable solve. The raw condition numbers are about 179 and 183,000 respectively and depend on units. A separate [linear transfer calculation](sixth_modes.py) predicts the change after tensor rematching and agrees with direct evolution of the exit pair to within 10⁻¹⁵ in absolute components.

The last column gives the smallest Euclidean perturbation in the two second-field targets alone that would erase B at fixed area. For the row vector g mapping such perturbations to changes in B, this distance is |B|/‖g‖ by projection. Each row uses its own field units. These distances are neither measured uncertainties nor bounds on model error.

## What survives a change of convention?

A targeted Claude Code review (Sonnet 5.5, Pro, text only) flagged the conditioning and the dependence on variables. In fact, even holding the histories fixed, a relabeling τ = σ + κσ² changes B to B − κA. For a field difference starting at fourth order, Δf₄σ² + Δf₆σ³, the same relabeling changes Δf₆ to Δf₆ − 2κΔf₄. Thus a zero sixth-order difference generally does not survive a change of amplitude convention. The reported tests fix the manuscript amplitude, phase, field slice and exit metric. The sign of B is **undetermined by the lower-order histories alone**.

The initial 16-point comparison at relative integration tolerance 2 × 10⁻¹⁰ failed the 2 × 10⁻⁶ relative solver-agreement check on the small kinetic residual (−0.00016198643 versus −0.00016198701). The recorded runs tighten the main integrations to 2 × 10⁻¹² and the absolute tolerance to 2 × 10⁻²¹ while retaining the same agreement criterion. This tests numerical stability within the equations used. It cannot certify their derivation.
