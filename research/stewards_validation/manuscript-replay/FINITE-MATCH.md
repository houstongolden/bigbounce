# Do the finite histories recover the same incoming measurements?

Yes for the four specified measurements in this projection, within numerical tolerance. At ε = 0.2, reconstructing separate earlier states and evolving through the bounce without a reset preserved both signs relative to the cubic limit Q(0) ≈ 2.08439509. The early states were inferred from the desired cut data. This tests reachability, not prediction from independently chosen early data.

| Preparation at ε = 0.2 | Kinetic Q | Expansion Q |
| --- | ---: | ---: |
| [Canonical scalar data, curvature pair rematched](NONLINEAR-EXIT.md) | 2.08264056 | 2.08837885 |
| Physical fourth harmonic, direct from cut | 2.08251870 | 2.08820634 |
| Physical fourth harmonic, early replay with DOP853 | 2.08251869 | 2.08820636 |
| Physical fourth harmonic, early replay with RK45 | 2.08251870 | 2.08820634 |

The shift from changing preparation is much larger than the spread between these numerical replays. At ε = 0.1 the direct physical comparison gives 2.08406677 and 2.08549826. All comparisons use the same phase, field slices, slope scaling and Euclidean metric.

## Four measurements per alternative

At the cut solve simultaneously for the fourth scalar coordinate and momentum and the third tensor coordinate and momentum. The targets are the carried cosine-four coefficients of transverse area and either kinetic ratio or volume expansion, plus the carried third curvature harmonic and scaled slope. Use exp(W−e), 1/N² and (2A+B)/N in the [constraint notation](CONSTRAINT-EXIT.md). Expansion residuals are divided by the fixed Hubble unit. The curvature pair is divided by ε³. All remaining canonical coordinates and momenta are held at the [previous cut initialization](NONLINEAR-EXIT.md).

The finite fourth-harmonic rule differs from the [sixth-order coefficient test](PHYSICAL-EXIT.md), which also adjusts mode two at order six. Do not interpret the difference between the two studies as a truncation error. Neither condition fixes every incoming field.

## Direct force check

At the cut, bounce and exit, hold the metric velocities, shift and lapse fixed. Evaluate the spatial mean of the reduced density and perturb each canonical coordinate individually by an imaginary step of 10⁻²⁰. Compare these partial derivatives to the projected evolution equations. The tensor momentum derivative supplies minus the tensor velocity after the standing-wave normalization. The scalar force includes the derivative of the background momentum subtraction. The check covers both mean forces, all retained nonzero scalar momentum rates, and both tensor rates. It shares the constraints, action and background with the solver. A missing term in the action could survive this test.

The largest absolute discrepancy divided by the fixed Hubble unit was below 1.87 × 10⁻⁹. Cancellation is worst at the bounce. This is a scale-normalized absolute check, not relative precision on every small mode.

## Uninterrupted control

For six harmonics per sector on 96 phase points, integrate each of the three states backward to φ = −0.16. Use the other solver for a single forward integration to the exit. Sample the dense solution at the cut without modifying it. Check each alternative against the independently returned carried state. The largest absolute component mismatch in the scaled units was below 8.25 × 10⁻¹⁴. The direct tests include eight harmonics per sector on 128 points. The largest ratio spread across the five physical ε = 0.2 runs was below 2.23 × 10⁻⁸. The RK45 direct solve uses relative tolerance 2 × 10⁻¹¹. The DOP853 direct solves and all early replays use 2 × 10⁻¹². All use background-residual subtraction.

[Source](finite_match.py) · [Numerical output](finite-match.txt). Run `python quintic.py "$HOME/Code" finite` from this directory with the original repository history and [dependencies](QUINTIC.md). The first fifteen rows are [fixed-slice momentum controls](NONLINEAR-EXIT.md). Matching residuals are ordered as area, second physical field, curvature, slope. The force rows list the three check events followed by the two exit components.

No continuum error certificate, preferred initial state, external replication or observation follows from these runs.
