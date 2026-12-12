# Does a third time help after testing every pair?

## Fixed comparison

The [earlier exploratory comparison](HELDOUT.md) held the exit fixed. Keep its three times A (original cut), B (−0.01590) and C (exit), lower kinetic condition, unit conventions and cap definition. Now allow AB as well as AC and BC. Minimize the stacked discrepancy separately for each design. Compare ABC with the largest minimized pair discrepancy at each phase, dividing each length by the square root of its number of times. This tests the value of a third time when all pairs are allowed. If measuring C is mandatory, AC and BC remain the relevant pairs.

Recompute the original 16 midpoints for comparison. Test 16 distinct phases (i + 0.25)π/16 for i from 0 through 15. Report counts, medians, ranges and which pair wins. Evaluate caps 0, 0.1, 1, 10, 100, 1000 and unlimited. Check phase indices 0 and 8 of the new set with Radau. Test the original ratios against the saved table. Check for sign transitions between caps on a denser logarithmic grid and distinguish observed brackets from any proof of uniqueness. A follow-up on the most informative change of winner may use additional probes. No physical probability, measurement noise or model error is assumed.

## Result

**There is no single adjustment threshold.** Seven of the 16 new waves switch the preferred design three times. For phase index 0, three samples first win near cap 264, lose near 351 and win again near 416. At index 8 the first observed win requires a cap near 13,762. These are radii in the [dimensionless sensitivity convention](HELDOUT.md), with no established physical prior.

![Teal denotes a three-time win. Indices 0, 1, 2, 12, 13, 14 and 15 have two separate teal regions.](pair-crossings.png)

| Cap | Three-time wins on new waves | Median ABC / best pair | Best pair counts AB, AC, BC |
| --- | ---: | ---: | ---: |
| 0 | 0 | 0.821 | 1, 2, 13 |
| 0.1 | 0 | 0.819 | 1, 1, 14 |
| 1 | 0 | 0.838 | 0, 1, 15 |
| 10 | 0 | 0.915 | 0, 1, 15 |
| 100 | 2 | 0.943 | 2, 1, 13 |
| 1000 | 14 | 24.802 | 4, 3, 9 |
| Unlimited | 16 | 25.581 | 4, 3, 9 |

On the original 16 waves, allowing AB reduces the unrestricted median from 26.019 to 24.890. On the new waves AB wins four pair comparisons at unlimited radius. The corresponding three-time ratios range from 1.402 to 175.650. These large ratios can reflect a tiny pair residual. This comparison measures the difficulty of fitting both histories with the same two adjustable coefficients under equal weights. It does not measure information in a detector or signal to noise.

## Exact comparison for fixed response matrices

Let Pᵢ be the **squared** minimized residual for each pair, and T the corresponding squared minimum for ABC. Restrict the optimal ABC fit to each pair. Call its excess squared cost above that pair's own optimum Eᵢ ≥ 0. Each time appears twice, so

    2T = Σ Pᵢ + Σ Eᵢ.

ABC wins per sample precisely when T/3 > max(Pᵢ)/2, equivalently

    Σ Eᵢ > Σ [max(Pⱼ) − Pᵢ].

The left measures the penalty for requiring one common fit. The right measures how far the weaker pairs fall behind the strongest pair. At zero radius all designs use the same input, every excess vanishes and a strict ABC win is impossible. Enlarging the ball decreases each optimized cost but need not preserve the ordering. This identity is algebraic and independent of the particular perturbation equations.

## Numerical checks and limits

- [Test plan frozen before the new evaluations](https://github.com/houstongolden/bigbounce/commit/cc0bff1613d9bb6f339f7fc5f12a30517cd35834). The two sets use the same model, energy and equations. The new phase index is zero based. All 16 phases were retained.
- [Main calculation](pairs.py) · [results and crossings](pair-results.txt). A logarithmic scan through saturation brackets changes of sign. A scalar root solve refines each crossing. We checked the original AC, BC and ABC lengths against the earlier records.
- [Separate QR and circle search](pair_crossings.py) · [boundary probes](pair-crossings.txt). The second optimization uses a QR solve inside the ball and a search over the boundary angle otherwise. It reproduces the direction of all 30 switches at radii 0.1% on either side. Where available, the printed probes use Radau. Radau checked indices 0, 8 and 14.
- [Between-grid check](pair_envelope.py) · [46 interval records](pair-envelope.txt). Both per-sample lengths, including the maximum over pairs, are nonincreasing. If the right endpoint of one curve exceeds the left endpoint of the other, it wins throughout. Subdivide until separated, excluding a ±0.1% band per crossing. Once all unconstrained fits are feasible the curves are constant. This checks the numerical fits outside the bands. No uniqueness inside the bands or rigorous error bound on the dynamics follows.
- A unit basis injection at index 14 left a 2.22 × 10⁻¹⁶ initial curvature mismatch, exceeding the 2 × 10⁻¹⁶ absolute tolerance. We kept the tolerance, halved the injected scalar data for all new phases and divided the linear differences by the same factor. Compared with the [14 prior unit probes](quarter-unit-partial.jsonl), the largest relative change in any reported cap ratio was below 2 × 10⁻⁸. The old midpoint calculation keeps the unit step.

## Replay

Use [the forward setup](FORWARD.md#replay) with Python 3.12. From this directory the following regenerates the measurements and graph. The archived partial unit-step run is only a diagnostic. Each JSON line contains the method, phase index, angle, normalized transfer matrix A and target y. Rows are ordered by A, B and C, each with two components.

    python -B forward_data.py early-run/bigbounce-review early-run heldout midpoint > midpoint.jsonl
    python -B forward_data.py early-run/bigbounce-review early-run heldout quarter > quarter.jsonl
    python -B forward_data.py early-run/bigbounce-review early-run heldout quarter 0 8 14 > quarter-radau.jsonl
    python -B pairs.py > pair-results.txt
    python -B pair_crossings.py > pair-crossings.txt
    python -B pair_envelope.py > pair-envelope.txt

[Original angles](midpoint.jsonl) · [New angles](quarter.jsonl) · [Radau](quarter-radau.jsonl) · [Dynamics and cap solver](heldout.py)
