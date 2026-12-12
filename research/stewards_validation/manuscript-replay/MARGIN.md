# How much omitted physics would reverse the comparison?

For the [fixed wave](SLICE-PAIR.md), the result nearest equality is fragile. A joint change of just **0.477%** in the two output histories could bring the 0.001 half-width result to equality if arbitrary correction directions were allowed. The instantaneous comparison requires **23.94%**. These are distances to a decision boundary, not estimates of the error.

| Field half-width | Ratio Q | Minimum joint change as % of joint norm | Absolute distance in cubic coefficient units |
| --- | --- | --- | --- |
| Instant | 2.0844 | 23.945 | 1.1972e−5 |
| 0.0001 | 1.9788 | 21.963 | 1.1367e−5 |
| 0.0005 | 1.2440 | 5.862 | 4.5943e−6 |
| 0.001 | 0.9798 | 0.477 | 5.2585e−7 |
| 0.005 | 0.8361 | 3.655 | 6.3568e−6 |
| 0.01 | 0.7988 | 4.479 | 8.5569e−6 |

## Exact distance for given outputs

Write C and M for the carried and matched curvature and scaled slope pairs, with the Euclidean norm at one instant or the proper-time RMS norm for histories. Use the same fixed background, measure and normalization in both. The test is Q = ‖M−C‖ / ‖C‖. In particular a change to C also changes the numerator. Treating numerator and denominator errors as independent would give the wrong joint metric.

For X = (C,M) the difference of squared norms is

    ‖M−C‖² − ‖C‖² = ⟨X, B X⟩,    B = [[0, −1], [−1, 1]].

Diagonalize B by an orthogonal transformation acting on the two preparations. Its eigenvalues are λ± = (1 ± √5)/2. Call the norms of the transformed outputs r− and r+. Equality requires the length vector r to lie on the positive ray perpendicular to

    n = (−√(−λ−), √λ+) / 5^(1/4).

For prescribed new lengths, aligning each transformed output with its original direction minimizes the perturbation by Cauchy–Schwarz. The closest length vector is the orthogonal projection onto that ray, since its direction has positive components. Hence the signed distance is n·r, positive for Q > 1. The absolute distance divided by √(‖C‖² + ‖M‖²) gives the percentage column before multiplying by 100. All sampled blocks have nonzero length and all comparisons are off the boundary. This proves the formula for the given outputs. Numerical trajectories and quadrature remain approximate.

## One calculable fifth-order term

Assume the odd tensor and even scalar hierarchy in the [projection derivation](https://github.com/houstongolden/bigbounce/blob/7732d3fab79792244e66f1fc6cf8f05b068ce596/research/stewards_validation/cubic-clock-persistence/FIFTH.md). After dividing by ε³, one known correction is ε²G. For each preparation its curvature component is 2Za₁ and its slope component is the proper-time product derivative divided by the same instantaneous frequency. The two retained fundamental contributions sum to a₁. We recompute both for this phase and preparation, without importing another wave's coefficient.

Across these six comparisons ‖G‖ divided by the absolute distance is at most 0.01613. Thus for |ε| ≤ 1 this term alone cannot reverse any of these inequalities. The amplitude condition here is only an algebraic comparison. It establishes no physical amplitude range. A sufficient test for the full correction ε²G + E is

    ‖E‖ < |n·r| − ε²‖G‖.

The missing E includes the remaining fifth-order terms 9b₃ + 2AW₂ − 4AW₄ and their scaled derivatives, any required higher-order rematching, and the remainder. A changed time measure or normalization must first be expressed in the same output space. We have no bound on E. Physical corrections may also be constrained to directions that cannot attain the minimum. No effective-theory cutoff or finite-amplitude robustness follows.

## Verification

Run `python slice_pair.py . margin` with the [slice replay dependencies](SLICE-PAIR.md). The [calculation](correction_margin.py) checks the projected equality, distance and signs at 99% and 101% of the displacement. [Outputs](margin.txt) compare DOP853 with 32 nodes per panel and Radau with 64. Both share the same background and retained equations. An independent Codex context checked the distance derivation. External review remains open.
