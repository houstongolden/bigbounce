# Which sign survives a change of readout?

For the two [uninterrupted histories](EARLY.md) in Section V of the [cubic review draft](cubic-review.pdf), lead with the **absolute separation** at the specified instantaneous exit. It decreases for kinetic matching and increases for expansion matching as the squared amplitude turns on. The relative separation can give either common sign with the very same trajectories.

Here C and M are the carried and alternative pairs of curvature and frequency-scaled proper-time slope. U and V are their first derivatives in squared amplitude σ at zero, after removal of the common cubic amplitude factor. Put D = M − C and W = V − U. Use one fixed positive definite matrix G on both pairs, with squared norm xᵀGx. A cross-term ρ means the diagonals are one and the off-diagonals are ρ. A slope weight h means G = diag(1,h²). These are sensitivity tests in the draft's units. Neither choice models a detector.

| Derivative at σ = 0 | Kinetic | Expansion |
| --- | ---: | ---: |
| Absolute gap, G = I | −4.584 × 10⁻⁷ | +2.376 × 10⁻⁶ |
| Relative gap, G = I | −0.02814 | +0.11532 |
| Relative gap, ρ = 0.03 | +0.01405 | +0.15757 |

## Why the relative test changes

For Q = ‖D‖ / ‖C‖, the sign of its derivative is the sign of

    (DᵀGW)(CᵀGC) − (CᵀGU)(DᵀGD).

This is quadratic in ρ or in h². For each solver order and each history there is one root in −1 < ρ < 1 and one in h² > 0. Evaluating at identity fixes the signs between roots. The original opposite signs persist for approximately −0.0822692 < ρ < 0.0200155, or, varying only h, for 0.00001550 < h < 2.60587. At h = 3 both relative slopes are negative. Even the ρ = 0.03 example has eigenvalues 0.97 and 1.03. The changing projection of the carried signal onto its correction matters.

## Sharp boundary for the absolute test

The absolute derivative is DᵀGW / ‖D‖. Let a be unit D and b be unit W multiplied by the sign of DᵀW. Then u = a+b and v = a−b are orthogonal, and

    4 aᵀG b = uᵀG u − vᵀG v.

The sign therefore survives **every** positive definite G with eigenvalue ratio below ‖u‖² / ‖v‖². Equality is attainable by aligning the largest eigenvalue with v and the smallest with u. Above the boundary that alignment reverses the sign. If v vanishes the sign is invariant. This is exact for the supplied nonzero vectors with nonzero dot product.

The numerical boundaries are about 4.48 × 10⁹ for kinetic matching and 1.03 × 10¹³ for expansion matching. These large ratios arise because the gap and its correction point almost along the same line. Tiny transverse components control the precise values. Both solver orders place both boundaries above 10⁹. This is a numerical sensitivity check, without validated integration error bounds. A change of time window can still remove the contrast. No finite-amplitude bound, preparation mechanism or observational conclusion follows.

## Reproduce

Use the [review dependencies](REFEREE.md) and an unused output directory. From this directory run

    python -B metric_check.py ./metric-replay

The [script](metric_check.py) verifies the matching ZIP digest, extracts it, inserts one vector print into the extracted early-state replay and runs both solver orders. It checks centered differences of the linearized pairs, the two metric counterexamples and perturbations 1% either side of each absolute boundary. The centered differences check differentiation of the readout only. Both orders share the same equations and implementation.

[Output](metric-results.txt) columns give backward solver, preparation, identity gap derivative, identity ratio derivative, critical ρ, critical h, critical eigenvalue ratio and ratio derivative at ρ = 0.03. The forward solver is the other of DOP853 and Radau. The underlying vectors are in the generated vectors.txt. The revised draft includes this result and the [window test](AUTHOR-REVIEW.md).
