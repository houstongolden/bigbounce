# How accurately must the exterior data be set?

For the [reconstructed cubic histories](BRIDGE-FULL.md), coordinated errors of about 16.37 parts per million in four coefficients at φ = −5.1 can erase the reference third harmonic. When errors are specified at φ = −0.16 on the same modified trajectory, the threshold is about 35.5%. These are worst-case componentwise boxes for a particular cancellation. They are not probabilities, tolerances on every initial state or measurements of a physical noise floor.

[Code](bridge_sensitivity.py) · [Results](bridge-sensitivity.txt) · [Pinned environment](bridge_sensitivity.sh)

## Two distinct sensitivity questions

Hold the linear tensor trajectory, background, momentum units and field labels fixed. At retained order the scalar second harmonic pair is driven by the linear wave. The cubic third harmonic pair is driven by that wave and the scalar pair. Thus the evolution of x = (Z, P_Z, a₃, P₃) is affine in x, even for finite changes of those coefficients. This argument does not apply to variation of the linear wave or to omitted perturbative orders.

**State inversion.** Let M take differences of x from the specified start to the right edge of the transition. For target error e there, the initial error is M⁻¹e. The largest absolute gain in the specified Euclidean coordinates is ‖M⁻¹‖₂. The relative condition number is ‖M‖₂ ‖M⁻¹‖₂. The code propagates the four canonical basis columns forward and integrates the inverse separately backward. These values depend on the chosen coordinates and units.

**Exit prediction.** Let E propagate differences to the exit instead. With A the exit linear amplitude, b = (2A, 0, 9, 0) E. For errors satisfying |δxᵢ| ≤ η |xᵢ| in the initial data of the matched packet, the largest possible change of the exit coefficient divided by its reference magnitude is exactly ηG, with

    G = Σ |bᵢ xᵢ| / |Rref|.

The triangle inequality gives the upper bound and aligning each signed contribution attains it. For an exact reference match with Rref positive, the two opposite sign choices at η = 1/G yield zero and twice Rref. Thus a strict guarantee below one reference magnitude requires η < 1/G. Individual rescalings cancel in this box definition, whereas mixing coordinates changes the admissible set.

| Start | State condition number | Absolute inverse gain | Exit prediction gain | Cancellation threshold |
| --- | ---: | ---: | ---: | ---: |
| −0.16 | 1.13–1.14 | 1.06–1.07 | 2.817–2.818 | 35.49–35.50% |
| −5.1 | (2.19–2.20) × 10⁸ | 14,690–14,710 | 61,088–61,099 | 16.36–16.37 ppm |

These ranges span four sampled switch half-widths, not continuous enclosures. The large early sensitivity results from cancellations. At width 0.01 the first two contributions are approximately −61 and +55. All four contributions plus the zero-data term near 7.74 leave only about 0.001953. Imposing a new relative box later changes the question. Propagating the original box would produce correlated errors.

## Numerical challenges

Run `bash bridge_sensitivity.sh sensitivity-build` with a fresh directory and the [full replay environment](BRIDGE-FULL.md). The script reads the eight saved inputs. For each start and width it compares forward and inverse matrices, checks the determinant and sums the predicted contributions against the zero-data run. At width 0.01 it also removes each of the four components separately in the full equations and compares the observed change with its predicted signed contribution. It tests both attaining sign patterns using the full 14-coordinate flow for all eight cases. The absolute cancellation and doubling errors are below 2 × 10⁻⁷ times the reference magnitude.

A Claude Code Sonnet 5.5 text review of the preliminary propagation checked the tangent formulas and the distinction between the two gains. The final checks include both signs and a tolerance relative to the positive reference. These are internal double-precision diagnostics. The large condition number warrants independent higher-precision testing. No uncertainty in the bridge, truncation or linear pair is included.

[Backward adjoint replay](BRIDGE-ADJOINT.md) checks the prediction gain with higher-precision state arithmetic. The background and large matrix condition number retain the limitations above.
