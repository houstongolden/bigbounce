# A second interval calculation of the expansion gains

The [moving-exit proof](COMMON.md) locates a simultaneous zero of the two expansion brackets for each reconstruction. Does coincidence force the two expansions to have the same gain?

## What the calculation uses

Run `python direct.py` with assertions enabled and [python-flint](requirements.txt). This calculation takes the two rectangles in (r,u) and the positive 1% calibration enclosure from the shooting proof. It does not use that solver's trajectory, h, sensitivity, clock targets or numerical gains.

The two branches start independently at the bounce. Use volume and longitudinal scale logs v and l, both initially zero, and s = s₀ exp(−v). Solve the differentiated Friedmann constraint together with Raychaudhuri in proper time,

    (6H − 3b) Ḣ − ρ_y ẏ = P,
                 2 Ḣ − γ y² ẏ = R,
    ẏ = [(6H − 3b)R − 2P] / [2ρ_y − (6H − 3b)γ y²].

The code divides by y for field-time integration. In a development run I reversed the numerator sign. The incoming wavenumber normalization failed immediately. The corrected expression above gives Hᵢ ≈ −1.781326 × 10⁻⁵. The arbitrary momentum normalization fixes w at 2 × 10⁻⁵ at the bounce. The independent interval for q₀ must contain Hᵢ² exp(2lᵢ), so q = q₀ r² exp(−2l) has the required incoming normalization.

Propagate two basis columns from the identity at the bounce to both endpoints via lapse and shift in [the original reduced equations](DERIVATION.md). The field and kinetic rows at either endpoint now act on the **same bounce data**. This avoids inversion of the nearly parallel entry rows. Step enclosures use strict Picard inclusion followed by Taylor order 15 with an interval order-16 remainder on each full step. The implementation checks y, the background determinant and the lapse denominator throughout, and excludes zero ẏ where the kinetic observable is evaluated.

## Avoiding cancellation

Write f for the field row and t for the tilt and displacement correction, so the kinetic row is f + t. Work with det(f,t) to test independence. For the momentum column, denote the entry and exit components by subscripts i and o. At a common zero the rows are proportional to their own incoming rows, so

    λ_φ = f_o / f_i,
    λ_X = (f_o + t_o) / (f_i + t_i),
    λ_φ − λ_X = (λ_φ t_i − t_o) / (f_i + t_i).

The last expression preserves the small difference directly. Off the common zero these ratios apply only to that column.

## Result

| Correction | λ_φ | λ_X | 10⁶ (λ_φ − λ_X) |
| --- | --- | --- | --- |
| Mixed | (0.999597590, 0.999597592) | (0.999590521, 0.999590523) | (7.068, 7.070) |
| Cubic | (0.999597583, 0.999597585) | (0.999590508, 0.999590512) | (7.074, 7.086) |

Bounds are rounded outward from the [Pro calculation](direct-output.txt). The field gain exceeds the kinetic gain in each model. The differences themselves are separated across the two examples, each evaluated at its own selected exit and wavenumber. Changing the clock still matters even when the bracket zeros coincide.

Both endpoint determinants exclude zero. Both same-clock entry/exit row determinants enclose zero, a necessary consistency check that cannot establish existence or uniqueness by itself. Those conclusions still rely on the shooting proof. Pro Codex developed both implementations using Arb. A different author and interval backend would supply a stronger replication.

## Manuscript assessment

Use as a scoped example of endpoint dependence if the underlying reduction survives referee review. Keep the interval details in a supplement. The existence of bounce solutions, gauge-sensitive propagation and anisotropic perturbation theory have substantial prior work. Compare [DHOST Bounce](https://arxiv.org/abs/2002.08269), [Allen and Wands on propagation through a bounce](https://arxiv.org/abs/astro-ph/0404441), [anisotropic Horndeski perturbations](https://arxiv.org/abs/2305.19171) and [Hamiltonian perturbations in Bianchi I](https://arxiv.org/abs/2003.08428). These papers set context for the calculation. This limited search establishes no priority. No measured signal or preferred physical clock follows.

A subsequent [two-variable contraction test](CROSSING.md) establishes local existence and uniqueness separately from shooting. The wider strip still uses the shooting proof.
