# Which additional harmonic tests the competing preparation?

In the [previous comparison](RIVAL.md), mode-two scalar momentum plus a free tensor pair reproduced the third-harmonic history within 0.008% at the selected direction. **That same scalar cannot directly drive harmonic five at this order.** Even with an independently fitted fifth-harmonic tensor pair, the fifth-channel residual is about 17% at that direction. This is a conditional test of two preparations in the axial model.

![A sixth scalar mode can fit the fifth harmonic very closely on its own. Jointly fitting the fifth and seventh leaves a substantially larger mismatch.](fifth-channel.png)

## Selection and assumptions

Keep the common fundamental and lower orders fixed. The target has one unit of fourth-order scalar momentum at harmonic four. We allow different fourth-order scalar inputs and fifth-order tensor inputs in the rival. These are differences in initial data. We do not derive either preparation from a vacuum.

Multiplication by the fundamental couples scalar harmonic n to tensor harmonics n ± 1. The mode-two input reaches one and three. Mode four reaches three and five. For the target the fifth-order difference at seven vanishes. A mode-six input can reach five but also drives seven. This last input enlarges the family because a single fundamental with harmonics bounded by perturbation order cannot generate mode six at fourth order. We allow a free seventh tensor pair in the enlarged test to give that rival the same flexibility in both channels.

Use the [previous notation](PROPAGATION.md). For m = n ± 1 write s = m − n. Each scalar contributes the following terms to the velocity, flux and curvature at harmonic m, in addition to the free terms:

    V = v(l − 2z)/2 + s A j/(2n)
    J = −s q A(2Fz + Gl)/2 + j v/(2n)
    Y = m² h + Σ s n A z.

Here the momentum rate receives m J/u. Thus Y₅ = 25h₅ + 4Az₄ − 6Az₆ and Y₇ = 49h₇ + 6Az₆ within this family. Each slope uses its own m√(Fq) divisor. The solver checks the trigonometric products against 32-point spatial sums at the measurement nodes, including explicit mode-two terms that should project out.

## Fit the channels separately and together

Use the same 128-node proper-time weighting, central field half-width 0.001 and disjoint windows centered 0.004 earlier and later as the prior test. Fit the fifth channel alone, then refit using both fifth and seventh pairs with equal weights. The target has no seventh channel, so both residuals use the same denominator. The mode-three fit separates algebraically because its adjustable inputs have zero columns in the two new channels. No mode-three data enter this table.

| Reference shear, fixed direction | Fifth only | Joint fit | Joint earlier | Joint later |
| --- | ---: | ---: | ---: | ---: |
| Free tensors only | 16.93% | 16.93% | 59.88% | 20.25% |
| Add mode-six scalar momentum | 0.000621% | 14.96% | 52.92% | 17.90% |
| Add mode-six coordinate and momentum | 0.000120% | 3.97% | 39.8% | 176% |

Across eight backgrounds at the fixed direction, the free fifth tensor alone leaves 16.82% to 17.14%. Adding scalar momentum at harmonic six gives a joint residual of 14.84% to 15.20%. In the directions chosen to minimize the earlier third-channel absolute residual, this joint fraction ranges from 11.74% to 12.42%. DOP853 and Radau differ by less than 3 × 10⁻⁶ in relative terms across the recorded residual fractions. They share the same equations.

The last two columns reuse the central joint coefficients. In the final row the reference joint design has condition number around 59 million and a scalar momentum coefficient of about −7,320 in units of the target input. The central fit is highly sensitive and extrapolates poorly. No prior on the size of the inputs is imposed. A small least-squares residual does not establish perturbative validity.

The comparison assumes access to both components of each channel over the window. It does not establish a detection threshold, specify an instrument, or prove unique reconstruction. Allowing still higher independent scalar harmonics could move the ambiguity to additional channels. Requiring equal incoming strain and shear would further restrict the free tensor data.

The [precision test](CHANNEL-PRECISION.md) relaxes equal weights and derives the separation criterion for additive errors.

## Reproduction

Use the [existing extracted kit](SEVENTH.md) and the stored weak directions from the [window test](TRANSPORT-WINDOW.md).

    python -B phase_family.py early-run/bigbounce-review early-run fifth > early-run/fifth-channel.txt
    cmp early-run/fifth-channel.txt fifth-channel.txt
    python -B check_fifth_channel.py
    python -B plot_fifth_channel.py

[Equations](fifth_channel.py) · [Checks](check_fifth_channel.py) · [Plot](plot_fifth_channel.py) · [Rows](fifth-channel.txt). Single rows contain solver, shear factor, direction label, column count, angle, condition number, target and residual norms for the fit, earlier and later windows, then coefficients. Joint rows omit the angle and give separate fifth and seventh residuals per window. Column counts 2, 3 and 4 refer to the free fifth pair, then added scalar momentum, then added coordinate. Joint fits append the free seventh pair. The weak direction minimizes the earlier third-channel absolute residual. It is not optimized for the new outputs.
