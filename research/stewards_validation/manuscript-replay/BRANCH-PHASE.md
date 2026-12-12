# Can the connected contracting branch prepare the waves in the two papers?

**The unmodified background runs out of contraction first.** Even starting slightly before the earlier turnaround and continuing all the way to the outgoing field slice, the two tuned scalar modes accumulate less than 0.031 radians of principal phase. A stronger statement holds for the cubic correction's linear tensor equation. No nontrivial real solution with comoving wave number up to 98 times the cubic paper's fundamental has two distinct zeros on this interval. This does not restrict forced harmonics or demonstrate a physical cutoff.

## What was known and what changes

The [earlier branch audit](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/CUTOFF-AND-MATCHING.md) already identified the turnaround near φ = −0.356. The [smooth bridge study](https://github.com/houstongolden/bigbounce/blob/190a13522684c3ae56db82bf087698e926ee631a/research/stewards_validation/bridge-state-preparation/README.md) propagates linear tensors on a modified geometry. It cannot select an interacting state for the cubic paper or a scalar state for the axial paper. Here we extend the [internal phase calculation](AXIAL-PHASE.md) on the original geometry and test the actual homogeneous tensor differential equation.

The two inputs differ. The axial shear seed is 1.7725099365127051 × 10⁻⁶. The [cubic packet](https://github.com/houstongolden/bigbounce/blob/190a13522684c3ae56db82bf087698e926ee631a/papers/cubic-boundary-response/data/results.json) records 1.7725104203235656 × 10⁻⁶. The interval runs use two separate boxes of radius 3 × 10⁻²², with no interpolation claim. The comoving tensor reference k₀ = 8.906660565627987 × 10⁻⁶ is held fixed in model units on both boxes. The scalar waves are independently tuned at each trajectory's axial lapse zero.

## Two different intervals

Both intervals end at the expanding g = 1 slice. The first starts at the cubic paper's initial φ = −0.16. The second starts at −0.357, extending across the turnaround. The bounds below round outward over the two boxes.

| Upper bounds | From −0.16 | From −0.357 |
| --- | ---: | ---: |
| Tuned scalar principal phase, cubic | 0.00182 | 0.00748 |
| Tuned scalar principal phase, mixed | 0.00749 | 0.03082 |
| Tensor principal phase at k₀, cubic | 0.00489 | 0.02026 |
| Tensor principal phase at 3k₀, cubic | 0.01465 | 0.06077 |
| Integral product B at k₀, cubic | 0.00002385 | 0.00041052 |

The principal phase is a propagation-distance diagnostic. It does not count oscillations of the full scalar system. For the tensor, a different argument bounds actual zeros.

## A zero-count bound independent of the initial tensor pair

Use the [linear part of the tensor equations](https://github.com/houstongolden/bigbounce/blob/190a13522684c3ae56db82bf087698e926ee631a/papers/cubic-boundary-response/code/tensor_feedback.py). With V the background volume, K = k/a∥ and F = 1 + 2 × 10⁶ X³,

    d(V Ȧ)/dt = −VF K² A,     L = ∫dt/V,     I = ∫VF K² dt,     B = L I.

Changing time to dλ = dt/V gives A″ + V²FK² A = 0. Apply the [classical Lyapunov inequality](https://ftp.gwdg.de/pub/misc/EMIS/journals/GMJ/vol4/v4n2-5.pdf#page=1). For completeness, suppose two zeros enclose an interval of λ-length l. Let M > 0 be the maximum absolute amplitude there. Applying Cauchy–Schwarz on either side of a maximizing point at distance d from the left gives

    ∫(A′)² dλ ≥ M²[1/d + 1/(l−d)] ≥ 4M²/l.

Integration by parts bounds the same integral above by M²I since the potential is nonnegative. Hence B ≥ 4 is necessary for two zeros. The product scales exactly as k². On the longer interval 98² × 0.00041052 < 4. On the shorter one 409² × 0.00002385 < 4. These are sufficient exclusion ranges, chosen after inspecting the bounds. They are neither sharp transition frequencies nor claims of effective theory validity up to these multiples. The argument covers the homogeneous operator at 3k₀. The actual third-order response has a source.

## Effect on the reference fundamental

On the shorter interval only, fix the cubic manuscript's A₀ = 0.8192279148168076 and physical momentum Π₀ = V Ȧ at entry equal to −0.46656965309535636 × 1.094606789093913 × 10⁻⁵. The second factor is the cubic packet's normalization. It is held fixed for the comparison on the axial box. Integrating twice yields

    sup |A−A₀| ≤ (L |Π₀| + B |A₀|)/(1−B) < 0.003.

Thus A stays positive. Its momentum starts negative and decreases, so the amplitude decreases monotonically. Direct propagation on the central cubic trajectory gives a decrease of 0.00273704. This concerns the linear fundamental only. It does not bound relative changes of a cubic signal near cancellation.

## Verification and limits

[Harness](branch_phase.sh) · [Interval calculation](branch_phase.cpp) · [Output](branch-phase.txt) · [Mode checks](branch_limits.py) · [Direct control](branch_tensor.py) · [Control output](branch-tensor.txt)

Run `bash branch_phase.sh branch-build` in a fresh directory argument using the [interval dependencies](ANGLE-CERTIFICATE.md), then `python -B branch_limits.py` against the committed output. Run `python -B branch_tensor.py` with the [proper-time dependencies](PROPER-REPLAY.md). The interval program accumulates both halves from the bounce to cover the entire specified interval. It verifies H positive at −0.357, negative at −0.355 and negative at contracting entry. Wherever H can vanish on the added segment it checks Ḣ < 0. It also checks D < 0 there. The relation V = seed/s supplies both volume factors. Summing symmetric bounds on (H+2s)dt before exponentiating encloses changes of longitudinal wave number between any two points. Only accepted steps contribute.

An initial direct integration missed the requested 2 × 10⁻⁸ relative agreement on auxiliary integrals. Tightening solver tolerances to 6 × 10⁻¹⁴ relative and 10⁻²⁰ absolute resolved the discrepancy without changing the comparison threshold. DOP853 and Radau then agreed on the five returned components. A Claude Code Sonnet 5.5 text review checked the variation estimate and a weaker B < 1 argument. It flagged the fixed normalization and distinct intervals. It did not run the code or review the stronger classical inequality application.

What remains is an explicit exterior with compatible background, scalar and tensor dynamics, controlled interactions and a justified state. A free initial pair is a boundary condition. The zero-count result gives no probability distribution over such pairs.

[Modified exterior comparison](BRIDGE-SCALAR.md) separately tests a switched ADM model and the initial data needed to preserve the original tensor fundamental.
