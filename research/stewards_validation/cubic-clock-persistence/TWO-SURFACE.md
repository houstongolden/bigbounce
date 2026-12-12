# Can one incoming state erase all three clock signals twice?

**At exit alone, yes. At the bounce and exit together, no.** For the [specified wave](CLOCK-SPREAD.md), allowing two scalar and two cubic tensor inputs changes the answer by almost eight orders of magnitude. All coefficients refer to the ε³ third harmonic of the normalized curvature difference. The linear wave, background, k, entry synchronization and clock definitions stay fixed.

| Allowed incoming changes | Largest absolute coefficient minimized over | Minimum |
| --- | --- | ---: |
| Cubic pair | Three exit clocks | ≈ 5.985 × 10⁻⁶ |
| Scalar and cubic pairs | Three exit clocks | 0 |
| Scalar and cubic pairs | Three bounce and three exit clocks | Between 8.90 × 10⁻¹⁴ and 8.93 × 10⁻¹⁴ |

These bounds hold separately at the nominal shear and throughout the [bracket containing the exact 1% target](DOMAIN.md). The optimizing inputs depend on the background. The very small positive residual is a mathematical distinction inside a specified truncation. Higher orders, small changes of preparation and numerical error could dominate it. No claim of observational sensitivity, typicality or a universal bound follows.

## One surface

For each surface j write the three outputs as (Fⱼ, Fⱼ + Kⱼ, Fⱼ + Eⱼ). F is the field-slice value. K and E are the kinetic and synchronized elapsed shifts relative to that value. In this note K denotes a shift, not a wavenumber.

Use x = (Z, P_Z) and y = (a₃, P₃) at entry, in the manuscript's canonical normalization. The scalar dynamics are linear with fixed quadratic forcing from the linear wave. The lapse, shift and elapsed displacement are affine in x. The cubic forcing is affine in x because the wave is fixed. Consequently F is affine in (x,y) while K and E are affine in x alone. No unknown cross products of x and y enter. [Validated transport](response_map.py) propagates the constant term and four response columns with the same interval steps as the paper comparison. At entry both canonical momentum columns acquire the factor P_* times the entry shear divided by the bounce shear.

At exit the two-by-two scalar matrix of (K,E) has determinant about 7.58 × 10⁻¹¹ with zero excluded. Therefore exactly one scalar pair makes the three values equal. The nonzero cubic coordinate gain then sets the common value to zero. At nominal shear one such input is approximately (−0.03575247, 0.07779450, 0.00631424, 0). The displayed numbers are rounded. The exact zero follows from invertibility, never from a tiny numerical residual. This particular fit leaves bounce values near −2.89 × 10⁻⁶. The second cubic degree of freedom can change the common bounce level, so that example alone does not establish impossibility.

## Two surfaces

The two-by-two tensor map from y to the two F values has determinant about 7.81 × 10⁻⁴, separated from zero. Thus for any x we can center the extremes on both surfaces independently. The minimum maximum absolute signal for that x is precisely half the largest of

    |Kⱼ|, |Eⱼ|, |Eⱼ − Kⱼ|     for j = bounce, exit.

[The optimizer](two_surface.py) checks all inactive inequalities after solving for equal positive values t of three signed differences

    a = −E_bounce,    b = E_exit,    c = E_exit − K_exit.

The matrix with rows (gradient, −1) is invertible. Positive weights approximately (0.716503, 0.188736, 0.094761) sum to one and make the weighted sum of the gradients zero. Therefore the weighted average of a,b,c is constant over the entire scalar plane. At the solution it is t. At every other point the largest absolute difference is at least t. The strict positivity of all three weights forces equality in all three active constraints at any optimizer. This identifies a unique scalar optimizer and centering fixes the cubic pair on both surfaces. The optimum is t/2.

## Independent arithmetic check

[The rational checker](rational_check.py) uses only the Python standard library and the exported interval rows. It does not call the optimizer or invert its matrix. For gradient vectors A,B,C of a,b,c, use the weights det(B,C), det(C,A), det(A,B), with a common sign chosen to make all positive. Their weighted gradient sum vanishes identically. Evaluate the normalized weighted average at a fixed translated scalar origin near the solution to limit interval widening. This lower bound is valid for every input. For the upper bound substitute one explicit decimal candidate into all six original output rows, using exact rational endpoint arithmetic. This substitution does not assume the candidate was computed correctly. The two checks share the interval transport and underlying equations.

## Replay

Use the [same environment](CLOCK-SPREAD.md). Run here with assertions enabled.

```sh
python response_map.py > response-output.txt
python response_map.py calibrated > response-calibrated.txt
for f in output calibrated; do
    python two_surface.py response-$f.txt > two-$f.txt
    python rational_check.py response-$f.txt two-$f.txt
done
python two_check.py refined
```

- [Nominal map](response-output.txt) and [optimizer](two-output.txt)
- [Calibrated map](response-calibrated.txt) and [optimizer](two-calibrated.txt)
- [Direct paper solver](two_check.py) and [numerical comparison](two-check-output.txt)

The last line of each map is JSON. Each surface carries F, K, E in that order. Columns are constant, Z, P_Z, a₃, P₃. The numerical comparison evolves all 14 paper variables and the passive clock for three input choices. Its floating-point discrepancies can approach the scale of the bound. The proof relies on enclosure and rational comparisons. Independent reconstruction of the transport and physical interpretation remains open.

Two additional checks help distinguish a small physical coefficient in the model from a floating-point subtraction artifact.

- `python direct_witness.py` takes the nominal decimal witness, sets the incoming state and [propagates it directly](direct_witness.py) without evaluating the four response columns. [The resulting intervals](direct-output.txt) enclose all six outputs in absolute value below 8.93 × 10⁻¹⁴. This shares the validated stepper and is an upper-bound check.
- `python test_rational.py` runs both exported maps and checks rejection of a zero input candidate, a spurious tensor contribution to a clock difference and a duplicated difference row.

The exact rational lower bound applies to all four real input parameters in the retained equations. The decimal witness uses substantially more digits than a physical model would ordinarily justify. Rounding those inputs can destroy near cancellation. An observational application would require separate controls on the omitted physics and preparation uncertainties.

## Sensitivity to the four incoming controls

The direct inputs are normalized perturbation coefficients, not fractional uncertainties on measured quantities. As a stress test, choose the intended four-vector first and then allow an adversary to change each of its entries by up to an absolute radius r. Keep the linear wave and background fixed. For each of the six affine output rows with slope vector m, the worst absolute output is

    |nominal output| + r ‖m‖₁.

The triangle inequality is attainable by choosing the four signs to reinforce that row's nominal output. Maximizing over the six rows commutes with maximizing over perturbations. Therefore even after reoptimizing the intended preparation, the robust optimum lies between the ideal optimum plus r times the smallest row norm and the ideal optimum plus r times the largest row norm. The rational verifier encloses every row norm between 10.72 and 10.74 on both maps.

| Absolute radius r in each control | Worst-case optimum, rounded |
| ---: | ---: |
| 0 | 8.91 × 10⁻¹⁴ |
| 10⁻¹⁴ | 1.96 × 10⁻¹³ |
| 10⁻¹² | 1.08 × 10⁻¹¹ |
| 10⁻⁹ | 1.07 × 10⁻⁸ |

At roughly 8.3 × 10⁻¹⁵ per input, the worst-case increase alone is comparable to the ideal optimum. This conditioning depends on the chosen coordinates and norm. No physical uncertainty distribution is implied. The same-order conclusion under two shear choices is a limited check. It does not quantify errors in the incoming wave, k, the gravity model or the perturbative truncation.

Claude Sonnet 5.5 inspected the optimization and supplied code without executing it. The review raised sensitivity, the role of the truncation and the risk of inconsistent constants. The stepper and constraint now share the background profiles and braiding coefficient, and the evolution and endpoint shift use the same k. The scalar and tensor hierarchy is affine exactly within the stated perturbation orders. A nonlinear completion could change it. The review is not external reproduction.

[Exact comparison outcomes and rounded sensitivities for nominal and calibrated maps](robust-output.txt)
