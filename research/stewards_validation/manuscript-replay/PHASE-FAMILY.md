# When is the incoming curvature slope impossible to match?

The failure of [geometric matching](GEOMETRIC.md) survives six choices of bounce shear, including zero and reversed shear. Its location moves. **The obstruction is local to the incoming slice.** It can occur without propagating the perturbation through a bounce, so it cannot by itself distinguish bounce dynamics.

## A criterion that does not use the chosen phase origin

Fix the same axial model, uniform-field slice and incoming strain, normal shear and curvature conditions. Let ω = √(Fq) > 0, let u be the momentum unit divided by background volume, and write the nonzero fundamental as (A,v/ω) = R(cos ψ,sin ψ). The rotation parameter θ used in the earlier runs is measured from a background-dependent vector. Here ψ is measured from the positive coordinate axis, modulo π.

Using the [two gain formulas](GEOMETRIC.md), define

    a = 9J/4 + 2D²/C
    b = 9ωD/(2C)
    L = 27J/8 + 6D²/C.

The incoming slope equation is g₂ r₂ + g₄ r₄ = 0, with r₄ set by the difference between the two fourth-order preparations. In these variables

    g₂ = uR (a cos ψ + b sin ψ) / (3ω)
    g₄ − g₂ = −u A L / (3ω).

For finite nonzero u, C and D, b is nonzero. There is one simple zero of g₂ per half turn, at ψ = atan2(−a,b) modulo π. It has A ≠ 0. At this direction the equation is incompatible **if and only if L r₄ ≠ 0**. If the product vanishes the slope equation alone leaves r₂ undetermined there. This statement presumes that the two preparations exist and that the other incoming conditions have already been solved. The distinct A = 0 branch remains outside this argument.

For a smooth change of the background preserving these nonzero factors, the simple zero and nonzero offset persist locally by continuity. If r₄ varies smoothly with phase, the required r₂ has a simple pole. This is a restriction on simultaneously specifying several incoming quantities. It does not imply singular spacetime evolution.

## Change the background and solve again

At field zero set H = 0 and bounce shear to the first column times 1.7725104203235656 × 10⁻⁶. Recompute the positive upper-branch field velocity from the constraint. Integrate the background and axial scale in both directions, rebuilding the local perturbation equations each time. Keep the matter profile, comoving wavenumber, units and incoming field −0.16 fixed. Varying shear changes the early physical wavenumber and the origin of θ. Both columns of angles are in radians. The last two columns show the remaining scaled slope term g₄ r₄ at the singular direction.

| Shear factor | Rotation θ | Direction ψ | Kinetic | Expansion |
| ---: | ---: | ---: | ---: | ---: |
| −1 | 2.159585 | 1.555061 | +7.977e−6 | −1.981e−7 |
| 0 | 2.155720 | 1.552078 | +7.979e−6 | −2.810e−7 |
| 0.5 | 2.153797 | 1.550596 | +7.993e−6 | −3.279e−7 |
| 1 | 2.151879 | 1.549121 | +8.015e−6 | −3.786e−7 |
| 1.5 | 2.149965 | 1.547652 | +8.046e−6 | −4.331e−7 |
| 2 | 2.148056 | 1.546189 | +8.085e−6 | −4.914e−7 |

DOP853 with 16 spatial samples and Radau with 32 gave directions within 4.73 × 10⁻¹² radians and slope offsets within 3.94 × 10⁻¹⁵. In each run the maximum absolute background constraint residual at 321 sampled field values was below 2 × 10⁻¹⁵ in code units. At offsets ±10⁻⁵ and ±10⁻⁶ radians, the product of offset and r₂ varied by less than 0.4% from its four-point average. Both integrations share the same equations. These comparisons are numerical diagnostics without certified error bounds.

## Manuscript decision

Keep this as a supplement to the preparation study. The analytic criterion explains the degeneracy. No result here tests the later residual ratios across backgrounds, establishes a preferred physical preparation or demonstrates novelty. [Arroja et al.](https://arxiv.org/abs/0907.3618) study second-order tensor matching across an abrupt transition. [Zhu et al.](https://arxiv.org/abs/2108.01339) study DHOST bounce spectra and initial conditions. These abstract-level comparisons do not settle priority for the constrained fifth-order problem. The [propagation control](PROPAGATION.md) finds a sign change in the exit slope ratio when the wave direction follows the matching failure. It disappears at fixed direction on the sampled backgrounds.

## Reproduce

Use the [existing extracted kit](SEVENTH.md) and run in this directory.

    python -B phase_family.py early-run/bigbounce-review early-run > early-run/phase-family.txt
    cmp early-run/phase-family.txt phase-family.txt
    python -B check_phase_family.py

[Runner](phase_family.py) · [checks](check_phase_family.py) · [data](phase-family.txt). Each fresh process rebinds the background before loading the response modules. Each header lists solver, shear factor, shear, bounce field velocity, maximum sampled constraint residual, ψ, rotation origin, L and u/ω. The next twelve rows follow the [phase test format](GEOMETRIC.md). Byte comparison assumes the same environment.
