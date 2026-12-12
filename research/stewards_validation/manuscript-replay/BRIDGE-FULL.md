# Does a matched linear wave determine the cubic signal?

**No, even on a fixed smooth transition.** The cubic paper's reference state has a classical continuation into the specified modified exterior at the retained orders. It requires nonzero earlier data to reproduce the entire target. Keeping its linear pair and clearing the twelve higher-order coordinates instead gives substantially different outgoing third harmonics. For all eight comparisons the signed gap at the start of the common interior already exceeds 99.96% of the final gap in the same normalization.

[Program](bridge_full.py) · [Pinned replay](bridge_full.sh) · [Numerical record](bridge-full.txt) · [Linear handoff](BRIDGE-SCALAR.md)

## The experiment

Use the [cubic reference packet](cubic-review.pdf), the packet's own seed 1.7725104203235656 × 10⁻⁶, and the [archived equations](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/tensor_feedback.py). The original trajectory starts at φ = −0.16 with the published linear pair and twelve zeros. Its outgoing coefficient is 0.00195289224818, reproducing Table I's value to the reported digits. The observable is the coefficient of ε³ cos(3u) in the normalized curvature difference,

    R₃ = 9a₃ + 2AZ.

A is the fundamental tensor amplitude, Z the scalar second harmonic and a₃ the cubic third tensor harmonic. The state ordering in the record is A, P, w, e, p_w, p_e, Z, P_Z, a₁₀, P₁₀, a₁₂, P₁₂, a₃, P₃. We keep the published momentum and Hubble units fixed.

1. At each switch half-width h, evolve the reference to the right edge r = −0.04 + h. Its full state is the target. The exterior and original coefficients agree there.
2. Integrate the full target backward on the modified background to −0.16 and then −5.1. For each start, replay those data through the transition. Continue from r to the outgoing g = 1 slice on the original interior.
3. Repeat each forward run with the identical starting A and P but all other coordinates zero. This is a separate history. No discontinuous reset is applied during either forward run.

| Half-width | Exit R₃ with higher orders zero at −0.16 | Exit R₃ with higher orders zero at −5.1 |
| ---: | ---: | ---: |
| 0.005 | 0.00724035 | 7.74363 |
| 0.010 | 0.00724079 | 7.74434 |
| 0.015 | 0.00724106 | 7.74533 |
| 0.020 | 0.00724119 | 7.74652 |

The reconstructed histories recover the reference exit to within 2.8 × 10⁻¹¹ in the DOP853 runs. For the zero-data alternatives the maximum absolute linear component error at r is below 4.5 × 10⁻¹². For each comparison divide the recorded signed gap at r by the signed exit gap. The ranges are 0.999647–0.999976 for −0.16 and 0.999992–1.000000 for −5.1, rounded outward. This is a ratio of differences of the same coefficient at different events, not a decomposition into causal percentages.

## What is required?

At h = 0.01 the full match requires Z ≈ −0.001397 at −0.16 on the new background. At −5.1 the corresponding Z is about 0.00428. In particular, clearing all twelve entries is incompatible with recovering this full state. For a regular finite-dimensional initial value problem the full target fixes a unique preimage on each specified trajectory. Inverting it says nothing about the probability of preparing it.

The single exit coefficient cannot determine twelve coordinates. In the [retained equations](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/tensor_feedback.py), the Z pair is forced by the linear wave and the 3k tensor pair depends on that wave and the Z pair. The homogeneous sector and cubic fundamental pairs do not feed either pair at this order. Keeping just the linear and these four higher-order coordinates therefore suffices for the same R₃ history. Even those four are not uniquely determined by one reading.

The early reconstructed data include coefficients of order 75 in the homogeneous coordinates and order 3,400 in one scaled cubic momentum. Nothing here shows that a chosen finite ε is perturbative. The numbers in the table are expansion coefficients, not measured amplitudes. The smooth onset, canonical coordinates, synchronization and finite start are assumed. There is no vacuum selection, probability measure, convergence estimate or observational prediction.

## Checks

Run `bash bridge_full.sh full-build` with a fresh directory, Git history and the [linear replay environment](BRIDGE-SCALAR.md). The wrapper extracts the archived source. The program compares the vector fields on the target at the right edge. It calls the archive's constraint, homogeneous and tensor-source tests at both edges and the midpoint for every width. It checks the full replay and separately compares the linear pair in the zero-data run. At width 0.01 it repeats both forward histories from both starts with Radau. The largest absolute difference from DOP853 in R₃ is below 3 × 10⁻⁸ there. Both solvers share the equations, background and inverse-prepared inputs. This is internal numerical verification.

## A separate test of which inputs matter

[Projection test](bridge_projection.py) · [Replay](bridge_projection.sh) · [Output](bridge-projection.txt)

Run `bash bridge_projection.sh projection-build` with the saved full record present. For each of the eight reconstructed packets, clear the four homogeneous entries and the four cubic fundamental entries at the start. Retain the linear pair, the scalar second harmonic pair and the cubic third harmonic pair. Propagate with the bridge material through exit, without inserting a stop at −0.16 for the earlier starts. All eight projected exit coefficients agree with the reference within 5.3 × 10⁻¹⁰ absolute. This reproduces the observable while deliberately changing the full state. The script separately asserts the signed gap ratio bound on every saved row.

Claude Code Sonnet 5.5 reviewed the setup as text. It flagged shared equations, the absence of a conditioning estimate and the need for an explicit gap check. The checks above address numerical reproduction only. The required inputs are for this truncated system. Inverse sensitivity to uncertain target data remains unquantified. The regression windows for the zero-input results were chosen after an exploratory run.

[State inversion and exit sensitivity](BRIDGE-SENSITIVITY.md) quantifies the effect of errors in the four active coordinates.
