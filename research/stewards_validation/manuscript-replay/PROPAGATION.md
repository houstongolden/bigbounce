# Does the exit slope distinguish bounce shear?

**The apparent sign change depends on the preparation.** With the wave direction tied to each background's [matching failure](PHASE-FAMILY.md), the signed exit slope relative to a free reference changes sign between shear factors 1.05 and 1.10. With one common wave direction it stays negative at all eight sampled factors. At both settings the slope changes sign between nearby observation times. The curvature itself remains nonzero at the central measurement. A small slope alone is a weak diagnostic.

![The moving direction gives a slope ratio from about −19% to +5%. With fixed direction the eight sampled ratios lie between −0.76% and −0.39%.](propagation.png)

The [windowed control](TRANSPORT-WINDOW.md) tests both components against the best free tensor history.

## What was changed

At field −0.16 keep the early tensor strain and normal shear equal through fifth order. Set the fourth-order scalar warp and mode-two momentum differences to zero. The two fourth-order prescriptions give a mode-four momentum difference r₄. Remove the fifth-order tensor retuning from both states. They now have equal incoming curvature and a generally unequal slope. This bypasses the singular division in the earlier preparation. No data are reset during propagation.

The first six backgrounds use the [same shear family](PHASE-FAMILY.md). After seeing the initial sign contrast we added factors 1.05 and 1.10 and the common-direction comparison. These are exploratory checks. The tracking direction solves g₂ = 0 separately on each background. The fixed direction holds ψ = 1.5491208500882307 radians in the (A,v/ω) plane. The reference factor 1 is common to both. The local frequency, wave magnitude and r₄ may vary with background. The ratio cancels a common nonzero amplitude multiplier. The output field is fixed at 0.0931431588607898 across backgrounds, with no claim of equal elapsed proper time.

## A free reference for the incoming difference

Use the curvature and scaled slope pair Y from the [geometric test](GEOMETRIC.md). Evolve the fundamental (A,p) and the homogeneous fourth-order scalar difference (z,r) at harmonic four. With lapse difference l, shift divergence j and v = u p, the resulting fifth-order mode-three tensor difference (h,k) obeys, in background time,

    ḣ = u k + v(l − 2z)/2 − A j/8
    k̇ = [−9 F q h + 3(q A(2Fz + Gl)/2 + j v/8)] / u
    Y₁ = 9h − 4Az,       Y₂ = Ẏ₁ / (3ω).

The scalar terms come from the difference frequency 4 − 1. Propagate two unit fundamental waves with unit r₄. Superposition and multiplication by r₄ recover each trial. Where the lower condition changes only r₄, identical signed ratios follow algebraically. The two lower conditions are not independent replications.

Let M(t) contain the readouts of two independent free third-harmonic solutions obtained by zeroing z, l and j. The reference exit pair is M(exit) M(entry)⁻¹ Y(entry). It transports the same incoming **readout** as a free tensor. This comparison generally requires a different initial tensor momentum. It is a specified mathematical control, not a second solution with identical full incoming fields.

For each interval difference M(t)⁻¹Y(t) at its endpoints and multiply by M(exit). The increments plus the reference sum to the exit pair. They combine scalar forcing and the time-dependent readout. Assigning an increment to an interval depends on the free reference and chosen boundaries.

| Reference shear, kinetic lower condition | Contribution to exit slope |
| --- | ---: |
| Free transport of initial pair | +8.14845e−6 |
| Field −0.16 to −0.02 | −6.29879e−6 |
| −0.02 to 0 | −2.27197e−7 |
| 0 to +0.02 | −5.01005e−10 |
| +0.02 to exit | −1.66405e−6 |
| **Actual exit slope** | **−4.20838e−8** |

In this example most cancellation is accumulated outside the central ±0.02 field interval. At exit the curvature difference is +1.07760e−7. Shifting the output field by −0.001 or +0.001 gives slopes +1.30048e−6 and −1.38720e−6. These values are perturbation coefficients. No finite-amplitude, observational or unique causal interpretation follows.

## Checks and reproduction

DOP853 and Radau each recompute the background and the reduced response. The largest difference across recorded output components was below 1.38e−12. At the reference shear and tracking direction with kinetic lower condition, direct subtraction of two full fifth-order integrations agreed with the reduced calculation at all five main events within 8.24e−16. Both computations use the same background and conventions. This check does not cover every background with full integrations.

Use the [existing extracted kit](SEVENTH.md) and run here.

    python -B phase_family.py early-run/bigbounce-review early-run propagate > early-run/propagation.txt
    cmp early-run/propagation.txt propagation.txt
    python -B check_propagation.py
    python -B plot_propagation.py

[Runner](phase_family.py) · [equations](propagate.py) · [checks](check_propagation.py) · [plot](plot_propagation.py) · [rows](propagation.txt). Each wave row gives method, factor, angle choice, rotation angle, lower condition, r₄, five chronological Y pairs, five exit contributions in table order and two neighboring Y pairs. High and low are additional controls at rotations 2.3 and 0.6128801228754006 radians. Direct rows report the maximum absolute discrepancy. Background headers use the earlier format. Byte equality assumes the original environment.
