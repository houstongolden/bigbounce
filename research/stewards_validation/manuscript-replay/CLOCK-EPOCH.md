# An expansion value does not identify the exit epoch

The [83.19% phase fraction](CLOCK-PHASE.md) applies to the falling branch of H. At the same H on the rising branch the fraction is 15.05%. Both epochs are expanding. They sample different times, with a maximum between them. The branch must be included in the definition of the measurement.

![Rising and falling expansion branches through the same background H and phase fractions on either side of the turning point](clock-epoch.png)

| Epoch | Field label | Proper time from bounce | H derivative | Opposite signs |
|---|---:|---:|---:|---:|
| Earlier equal H | 0.09167623 | 0.814254 | +5.020 × 10⁻⁷ | 15.05% |
| Maximum | 0.09234024 | 0.838818 | 0 | Undefined |
| Reference exit | 0.09314316 | 0.881412 | −1.676 × 10⁻⁷ | 83.19% |
| Later | 0.12000000 | 11.5568 | −1.753 × 10⁻⁷ | 77.00% |
| Last sample | 0.16000000 | 43.4784 | −1.675 × 10⁻⁷ | 30.87% |

The common H is 0.00024361045884 in the background units. Its maximum lies 5.147 × 10⁻⁹ higher. Fractions compare the field and scalar-flow expansion curvature coefficients for one reset prescription, over the same equal-energy initial angle as before. That angle parametrizes the initial position and velocity pair. It is distinct from the spatial coordinate along the periodic wave.

## A clock singularity and a separate regular zero

Write q for the mode-two perturbation of the expansion of scalar normals. With S from the [displacement law](CLOCK-GRAPH.md), form the regular numerator

    N = 3 Ḣ R_field − S q,       R_expansion = N/(3 Ḣ).

At the maximum, N for the reference wave is 8.631 × 10⁻¹¹. The linearized time shift cannot be solved there. At generic phases multiplication by the sign of Ḣ explains the reversal across the pole. The one-sided formal phase fractions are complementary, 16.314% and 83.686%. No fraction is assigned at the pole. These limits take amplitude to zero first. Neither the large coefficients near the pole nor the complementary limits provide evidence for a dynamical instability.

There is a different effect at φ ≈ 0.15975599. For the reference wave the expansion coefficient crosses zero while Ḣ ≈ −1.675 × 10⁻⁷ and the field coefficient is 0.000161438. This zero is regular and specific to one angle.

## Check the two graphs at finite amplitude

[Level-set solver](clock_fold.py) uses the reference reset wave and solves

    3 [H(t) − H_exit] + ε² q(t) cos(2u) = 0

by bisection at every angle on each branch. It retains time dependence in this equation and computes induced length and curvature on the graphs. The test isolates the second harmonic of the clock and omits homogeneous perturbations and higher dynamical orders. It deliberately retains nonlinear sampling of the truncated fields. It cannot establish a physical amplitude bound.

| Probe ε | Earlier absolute relative error | Later absolute relative error |
|---|---:|---:|
| 0.100 | 81.18% | 13.48% |
| 0.040 | 11.57% | 1.54% |
| 0.020 | 2.91% | 0.387% |
| 0.010 | 0.729% | 0.097% |

Errors compare the projected curvature divided by ε³ with its cubic limit. The last two halvings reduce the errors by about four each. The local roots merge near ε = 0.12131 at cos(2u) = −1 in this restricted reconstruction. Close to the maximum a time Taylor series starts with a quadratic term. A regular linear displacement requires ε² |q| |3Ḧ| much smaller than (3Ḣ)². Large errors can precede the loss of a graph.

## Evidence

- [Epoch scan](clock_epoch.py) and [results](clock-epoch.txt) use DOP853 and Radau with different fitting angles, plus a finite difference check of Ḣ. The turn is located without dividing by Ḣ.
- [Cross-check](epoch_check.py) reintegrates the background in proper time from shared bounce data. It also evaluates a third set of four angles with the original 14-state equations in field time. At both matched epochs, 0.12 and 0.16 the phase fractions agree within 2 × 10⁻¹³. These checks share theory and inputs.
- [Refinement results](clock-fold.txt) compare 501 time points and 128 angles with 1001 points and 256 angles. Maximum relative change across the fold amplitude and ten projections is below 8 × 10⁻⁸. The earlier 2.5 × 10⁻¹¹ graph check concerned curvature coefficients at the regular reference exit, not the turn numerator.

Run from a full checkout with the same dependencies as the phase scan.

    bash clock_epoch.sh "$HOME/Code/clock-epoch-fresh" > epoch-run.txt
    cmp epoch-run.txt clock-epoch.txt
    sed -n '/^proper-time partner/,$p' "$HOME/Code/clock-epoch-fresh/full-check.txt" | cmp - clock-fold.txt
    python -B plot_epoch.py "$HOME/Code/clock-epoch-fresh/papers/cubic-boundary-response/code"
