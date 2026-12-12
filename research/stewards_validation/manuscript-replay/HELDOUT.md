# Fixed test of the second measurement

## Protocol fixed before evaluating the new waves

Use the [free scalar experiment](FREE.md) and its exit. Compare the original cut against field −0.01590 without rescanning. Test the 16 midpoint angles of equal bins on [0,π). Check for overlap with prior forward runs. Compare the two fourth-order choices with the lower kinetic condition fixed. Use absolute residual length after least squares with the same two adjustable inputs. A gain above one favors the proposed field. Report all losses and the median. Treat numerical ties cautiously.

Use three input regimes. Freeze the free pair, allow unlimited adjustment, or cap its initial second-harmonic change in (relative area, kinetic ratio) at 0.1, 1 and 10 times the fourth-harmonic kinetic difference of the alternatives. Both components are dimensionless perturbative coefficients. The caps test sensitivity to an explicitly declared norm. They are not empirical priors. Record the per-readout absolute error tolerance for the ordering under equal additive target error bounds with fixed transfer.

Run DOP853 on all angles. Recheck the first and ninth angles with Radau, including direct fifth-order evolution of the fitted initial data. Use an additional solver check on the largest failure if any. Retain all cases. No change to the reviewed PDFs.

## Results

**Keep the original cut as a control.** At unlimited adjustment, replacing it improves the residual in 14 of 16 tests. The median ratio is 1.544. The direction reverses at two phases. With the free pair fixed the median advantage is only 1.1%. The 18.66× improvement on one selection wave was near the upper extreme of this test.

![The median gain rises from 1.011 with fixed inputs to 1.544 without a cap, but each group includes losses.](heldout.png)

| Cap | Improved | Median ratio | Range | Losing phase indices, zero based |
| --- | ---: | ---: | ---: | --- |
| Frozen | 14 | 1.011 | 0.99955–1.365 | 14, 15 |
| 0.1 | 15 | 1.011 | 0.99965–1.446 | 14 |
| 1 | 15 | 1.030 | 0.97344–1.886 | 11 |
| 10 | 13 | 1.279 | 0.92560–2.074 | 4, 5, 11 |
| Unlimited | 14 | 1.544 | 0.53438–18.530 | 2, 13 |

A ratio above one means that the two preparations are harder to match at the new pair of events. These deterministic angles are equally spaced, so the counts are descriptive. They do not establish the fraction of the full phase circle or the probability of an observation. The smallest separation from an earlier forward-test phase is 0.00563 rad. All waves use the same reconstructed history, energy and equations.

### What the cap means

Let h be the fourth-order harmonic-two warp and momentum change introduced in the [identification test](FREE.md). B maps it to the changes in harmonic-two relative area and kinetic ratio at the early slice. The common lower-order terms cancel in the difference. This leaves twice the warp and minus twice the lapse change. Evaluate B by subtracting the initial constraints with and without unit shifts. Let s be the absolute harmonic-four kinetic difference of the two unadjusted alternatives. Fit with ‖Bh‖₂ ≤ cap × s. This normalization compares different harmonics at the same perturbative order. It is a declared experimental convention. No external measurement fixes such a radius.

For target difference y and transfer T the objective is the length of y − Th in the same four coordinates as before. Put A = s T B⁻¹ and h = s B⁻¹x. If the unconstrained least-squares solution is outside the ball, solve (AᵀA + μI)x = Aᵀy with μ positive and ‖x‖ equal to the cap. The script evaluates the singular-value formula, brackets the multiplier and checks stationarity. The frozen case evaluates the unadjusted difference directly.

### Error sufficient to change the ordering

Distance to the feasible set of predictions is 1-Lipschitz in y. If each stacked target changes by less than half the absolute difference between the two optimized residual lengths, the ordering survives. For a cap c and perturbation of the normalized transfer δA, replace each target error by ‖δy‖ + c‖δA‖, using the spectral norm for the matrix. This follows by testing each optimum in the other problem. The matrix term gives no guarantee with unlimited adjustment. All bounds hold with the same feasible ball. They specify the accuracy needed, without bounding truncation error in the actual dynamics.

For the largest relative loss (index 2 at 0.490874 rad, unlimited), the original and new lengths are 8.9972 × 10⁻⁷ and 4.8080 × 10⁻⁷. The threshold per four-component target is therefore 2.0946 × 10⁻⁷ in these scaled coefficient units. The second solver reproduced the loss. Across the unlimited group the smallest threshold is 1.8642 × 10⁻⁹.

## Exploratory follow-up after seeing the test results

[Follow-up with every pair and 16 further phases](PAIRS.md) includes the previously excluded pair that omits the exit.

Could the two observation pairs prefer incompatible initial adjustments? Stack all three times and fit **one** adjustment. To account for the added sample, compare the residual per square root of the number of times against the better of the two original designs at each phase. This is an oracle comparison with equal component weights. It does not model measurement noise, physical accessibility or cost.

With unlimited adjustment the three-time design improves on both two-time designs at all 16 phases on this scale. Its median advantage is 26.0× (range 2.04–177.86×). The large ratios can arise when both separate fits are exceptionally good. At every finite cap tested, including zero, the best pair instead wins at every phase on this scale. The unrestricted result is highly sensitive to how much freedom is assigned to the initial conditions.

The unnormalized three-time residual cannot decrease because the fit adds nonnegative squared errors. That fact alone would not imply improvement after scaling. The three-time comparison was devised after the two-time test, so it needs a new independent evaluation. The two-time results and exploratory comparison are separate from the frozen review PDFs.

## Reproduce

Use the [forward driver](forward_data.py) with the [kit setup](FORWARD.md#replay) from this directory. Use an empty output directory. The second argument points to an existing scratch parent.

    mkdir verify-times
    python -B forward_data.py early-run/bigbounce-review verify-times heldout > verify-times/heldout-data.txt
    python -B forward_data.py early-run/bigbounce-review verify-times heldout 0 8 2 > verify-times/heldout-radau.txt
    python -B forward_data.py early-run/bigbounce-review verify-times heldout triple > verify-times/heldout-triple.txt
    python -B forward_data.py early-run/bigbounce-review verify-times heldout triple 2 8 13 > verify-times/heldout-triple-radau.txt
    python -B check_heldout.py verify-times

[Calculation](heldout.py) · [Checks](check_heldout.py) · [Plot](plot_heldout.py) · [Protocol commit](https://github.com/houstongolden/bigbounce/commit/f3bbc59a359d081082010e37b992a26a3b752f7a)

- [Two times](heldout-data.txt) and [Radau checks](heldout-radau.txt) give method, index, angle, cap, original and new lengths, ratio, target error threshold and largest direct discrepancy. Radau directly integrates the fitted alternatives for nonzero caps at indices 0, 8 and 2.
- [Three times](heldout-triple.txt) and [Radau checks](heldout-triple-radau.txt) use the same first six columns followed by raw three-time length, normalized ratio to each pair and direct discrepancy. The unrestricted fits receive direct checks on every wave with DOP853 and on indices 2, 8 and 13 with Radau. Zero in a discrepancy column is a placeholder when the check was skipped. The largest direct discrepancy was 2.43 × 10⁻¹⁴ in scaled coefficient units. Both solvers use the same model.
