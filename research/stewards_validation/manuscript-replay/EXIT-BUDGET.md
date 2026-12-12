# How accurate must a finite-amplitude calculation be?

For the instantaneous exit of [Section V.B](cubic-exterior.pdf#page=5), the kinetic comparison sets the tightest requirement. At ε = 0.1 a joint error of 2.56 × 10⁻⁹ in the normalized carried and kinetic pairs can erase the decrease from Q(0). That is 1.38% of the joint quintic contribution. The corresponding expansion threshold is 4.18%. The ordering of the two alternatives tolerates a larger joint error.

These are distances to equality for the truncated outputs. They give a **conditional test** for a nonlinear solver. We do not have upper bounds on the actual remainders. The amplitudes are numerical targets in the paper's normalization, without a claim that perturbation theory applies up to those values.

## Sufficient bounds across an interval

Let s = ε². Remove ε³ from each curvature and scaled slope pair, keeping the same field events, phase, units, and Euclidean metric. Stack pairs as rows. Write the exact normalized output as X + sV + s²R(s), where X and V are the fixed cubic and quintic coefficients. For each column of the table require the Frobenius norm of R(s) over the indicated rows to be strictly below the number shown throughout the interval. Each comparison is against the fixed cubic limit or against the other alternative at the same s. C, K, E denote carried, kinetic and expansion.

| Range | Q_K < Q(0), C K | Q_E > Q(0), C E | Q_E > Q_K, C K E |
| --- | ---: | ---: | ---: |
| 0 < ε ≤ 0.01 | 2.20e−3 | 8.99e−3 | 2.00e−2 |
| 0 < ε ≤ 0.03 | 2.47e−4 | 9.96e−4 | 2.22e−3 |
| 0 < ε ≤ 0.10 | 2.56e−5 | 8.61e−5 | 2.00e−4 |
| 0 < ε ≤ 0.20 | 9.11e−6 | 1.86e−5 | 5.01e−5 |

Values rounded down from both integrations. The bounds apply to the supplied coefficients. They do not enclose numerical errors in X, V or Q(0). For a fixed amplitude, include numerical error on the normalized output in the distance budget before using it. Uncertainty in the comparison threshold Q(0) requires a separate allowance.

## Derivation

Write F(Y) = tr(Yᵀ H Y). For either individual comparison the two rows of H are (1−q²,−1) and (−1,1), with q = Q(0). This accounts for the carried error entering both numerator and denominator. For the ordering, subtract the squared gaps. The three rows are (0,1,−1), (1,−1,0), (−1,0,1). Both forms have just one positive and one negative eigenvalue, denoted p² and −m². In the orthonormal eigenbasis let t and r be the norms of the positive and negative rows. The null space is unrestricted.

Equality is the ray pt = mr in the nonnegative (r,t) quadrant. Keeping each row direction minimizes distance for given row lengths by Cauchy–Schwarz. Orthogonal projection onto that ray gives the exact distance

    d(Y) = |pt − mr| / √(p²+m²) = |F(Y)| / D(Y)
    D(Y) = √(p²+m²) (pt + mr).

For Y = X + sV, choose the sign of F so that the desired inequality reads s(a+bs) > 0. The code checks a > 0 and a+bS > 0 at each upper endpoint S. Since D is convex, it is bounded above by the larger endpoint value along this segment. Consequently for 0 < s ≤ S,

    d(Y)/s² ≥ (a/S + b) / max[D(X), D(X+SV)].

The carried norm remains nonzero by the reverse triangle inequality even after allowing that error. The nearest equality and a step 0.1% beyond it are checked at every sampled endpoint. Arbitrary error directions are allowed. The nearest error need not be dynamically realizable.

## Independent check and open gate

[Two integrations](exit-budget.txt) use DOP853 and Radau. [A separate 55-digit calculation](check_exit_budget.py) solves (I + λH)W = Y for F(W) = 0, checking positive definiteness by Cholesky factorization. At that λ the strictly convex Lagrangian is minimized by W, which proves global minimality on the equality set. All 24 distances agreed within 2.48 × 10⁻¹⁰ relative to the printed results. This checks the projection using shared numerical inputs.

The [seventh-order difference](EXIT-CONTRAST.md) cannot supply the needed upper bound. A common shift of both alternative seventh-order pairs leaves that difference unchanged while changing each alternative's error relative to C. Higher orders are also unbounded by this calculation. The next test requires separate absolute errors on each history or a direct enclosure of the signed quadratic forms.

From this directory with full history, the [quintic dependencies](QUINTIC.md) and mpmath, run

    python quintic.py "$HOME/Code" budget
    python check_exit_budget.py

The second command reads the committed decimal output. The earlier [margin calculation](MARGIN.md) uses a different threshold, Q = 1.
