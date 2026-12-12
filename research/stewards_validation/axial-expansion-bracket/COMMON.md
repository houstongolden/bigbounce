# When two choices of clock agree on a wavenumber

Hold the entry fixed at the contracting root of g = 1 and move the exit along the background. At each event compare the local uniform-X and uniform-field surfaces through that event. Follow the [expansion bracket](DERIVATION.md) for each choice, using the same clock at both ends of each bracket. Use the positive shear calibration at 1% and write u for exit field minus the expanding root of g = 1.

## Candidate result

For **each** correction there is exactly one pair (u,r) where both brackets vanish in −0.001 ≤ u ≤ 0 and 0.10 ≤ r² ≤ 0.26. The two corrections give disjoint exit intervals. All coordinates below are dimensionless in the benchmark convention.

| Correction | Enclosure for u | Enclosure for r |
| --- | --- | --- |
| Mixed | (−0.0005582974, −0.0005582954) | (0.455770615, 0.455772615) |
| Cubic | (−0.0005580927, −0.0005580907) | (0.380748060, 0.380750060) |

This is a local statement for two specified clocks. The exit is selected to achieve coincidence. No clock-independent scale, preferred exit or observational signature follows.

## How to test for coincidence

Let x = r². At fixed u, write R for the propagated ratio h minus the endpoint target. A zero means the final expansion covector transported to entry is proportional to its own initial expansion covector. The two clocks have separate initial conditions for h. They share a background and bulk equations.

1. Integrate both ratios and their x derivatives over the restricted x band [0.10, 0.26], together with point trajectories at reference values c. The incoming conditions use the full derivative of the respective target. A finite ratio throughout follows from the validated flow and the exponential solution for the curvature starting at one. On every accepted exit box the code checks y > 0, C > 0, nonzero dy/dφ and positive 1 + τD for each clock across that band. These bounds and smooth coefficients give smooth targets on the strip. The kinetic surfaces are two separate local graphs. The intervening trajectory passes through a zero of dy/dφ outside the strip, where propagation uses φ alone.
2. For each accepted time box, bound the derivative Rₓ over the entire band by an interval M strictly above zero. Require c − R(c)/M strictly inside the band. To see why this proves existence, apply the mean value theorem between c and each band edge. At either edge e the residual is m[e − (c − R(c)/m)] for some m in M. The two edge signs are opposite. Strict monotonicity gives uniqueness and the same enclosure contains the root.
3. Each simple root varies smoothly with u. Bound the difference x_X − x_φ at both ends of the time interval. Disjoint bounds exclude coincidence throughout the entire time box. In every remaining box, evaluate dx/du = (target′ − h′)/Rₓ for each clock on the intersection. Primes hold x fixed. The denominator still uses the conservative whole-band enclosure M. At a root, replace h in the bulk rate by the endpoint target. Differentiate the target by a first-order series along the background. A strictly negative difference of speeds at every possible coincidence forces every crossing to go from positive to negative. With opposite signs at the ends, exactly one crossing follows.
4. At each possible coincidence, compare the two incoming targets. Disjoint values imply distinct lines m = (Δ/w + target)ζ in the entry phase plane. Their only common vector is zero. Thus a shared wavenumber does not imply a shared nonzero perturbation of vanishing expansion for both clocks.

## A consequence for the full transfer

Take the two rows of a matrix L to be the field and kinetic expansion functionals in the same (ζ,m) basis, in that order. At each endpoint the rows are (Wκ, −W) with clock-specific W and κ. In particular

    det L = W_φ W_X (κ_X − κ_φ)
          = w (τ_X − τ_φ) (Δ² + Gq).

For the unit-determinant bulk transfer U, at a simultaneous zero

    L_out U = diag(λ_φ, λ_X) L_in,
    λ_φ λ_X = det L_out / det L_in.

The entry separation test makes this division legal. Each λ is nonzero by invertibility and nonzero endpoint rows. Hence det L_out ≠ 0 follows at the coincidence from this identity. There is no separate interval test of the exit factor Δ² + Gq. Thus the two measured expansions form coordinates on the reduced solution space at either end, and the transfer in these endpoint coordinates is diagonal. The two gains need not coincide. The mixed-clock brackets remain nonzero. This excludes interpreting the coincidence as erasure of perturbations or as simultaneous vanishing of both expansions for a nontrivial state.

## Replay and conditioning

Use the [pinned environment](requirements.txt), with assertions enabled.

    python common.py
    python common_check.py

[The interval run](common.py) checks the entire strip with adaptive subdivision. It separately brackets the gap sign near each numerical guess and bounds the common r on that small box. The guesses guide the choice of evaluation points only.

[The floating-point check](common_check.py) uses the constraint-differentiated background, searches for coincident roots, then propagates both canonical columns and constructs the expansion rows directly from lapse and shift. On Pro the two inferred off-diagonal entries had maximum magnitude below 3.1 × 10⁻⁹ in both examples. The diagonal entries were approximately 0.999598 and 0.999591. These are numerical diagnostics. In the stated (ζ,m) coordinates the entry matrices had 2-norm condition numbers about 1.52 × 10⁷ and 1.93 × 10⁷ respectively. The rows are nearly parallel. Exact independence gives no guarantee of accurate reconstruction from noisy inputs. Conditioning depends on the chosen coordinates and units.

Claude Code Sonnet 5.5 reviewed a supplied proof sketch and interval source without execution. It requested the local graph, band, overlap and determinant qualifications above. Both calculations are by Pro Codex and share theoretical assumptions. The second does not supply independent interval validation.

[Direct interval propagation](DIRECT.md) subsequently checked both endpoint determinants and bounded the two gains separately. They differ even at coincidence.
