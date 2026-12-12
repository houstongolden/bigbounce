# The small contrast conceals a common correction

For the [two preparations on page 5](cubic-exterior.pdf#page=5), the individual quadratic coefficients of the exit ratio are both negative and much larger in magnitude than their difference. In this extension the first correction to the kinetic ratio remains negative and that to the expansion ratio remains positive when the **seventh-order exit pairs** are evaluated for 0 < ε ≤ 0.2. The comparison is to the common cubic limit. This is a statement about specified polynomials. The full nonlinear histories have no demonstrated remainder bound.

| Alternative | Q′(0) | Coefficient of s² | Q at ε = 0.1 | Q at ε = 0.2 |
| --- | ---: | ---: | ---: | ---: |
| Kinetic | −0.028138 | −0.392895 | 2.084074 | 2.082642 |
| Expansion | +0.115320 | −0.391594 | 2.085509 | 2.088380 |

Here s = ε² and Q(0) ≈ 2.084395. The last two columns take the ratio of norms after truncating the exit pairs. They do not truncate the ratio itself. The difference of the quadratic coefficients is +0.00130111, recovering the [earlier differential calculation](EXIT-CONTRAST.md). Its small size alone would have given a misleading impression of the individual corrections.

## Which histories are specified?

Start from the [fourth-order mean](VOLUME-FOUR.md) and [all three fifth-order tensor modes](TENSOR-FIVE.md). Set the sixth-order scalar pairs in modes two and four and the seventh-order tensor pair in mode three to zero on the carried early slice. At the cut, copy those two scalar pairs from the carried state into both alternatives. Adjust each seventh-order tensor pair so its third curvature harmonic and scaled slope agree with the carried values there. Integrate forward on the same field clock. These additional data specify one extension. Equal sixth-order canonical pairs do not enforce equal kinetic ratios or expansions. The alternatives' new data are prescribed at the cut and have not been propagated back to an earlier preparation.

## Projection and checks

Take the seven variations of the [axial Routhian](https://github.com/houstongolden/bigbounce/blob/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence/FOURTH.md) before inserting the lower-order fields. Differentiate three times in s at zero and divide by six. Project onto modes two and four and solve the same linear constraints as at fourth order. The sources include both first times fifth and third times third tensor products. The sixth-order mean and mode six cannot feed tensor mode three by multiplying the fundamental. This is a projected calculation, not a complete seventh-order spacetime.

For a tensor coordinate a at harmonic n and transverse warp Z at harmonic j, the cross term −2 Z′a′ contributes jn times their product to harmonic j+n and its negative to |j−n|. At order seven this leaves the following contributions to mode three. Subscripts denote harmonics and superscripts in parentheses denote amplitude orders.

    9 a₃⁽⁷⁾ + 2 a₁⁽¹⁾ (Z₂⁽⁶⁾ − 2 Z₄⁽⁶⁾)
             + 2 a₁⁽³⁾ (Z₂⁽⁴⁾ − 2 Z₄⁽⁴⁾)
             + 2 Z₂⁽²⁾ (a₁⁽⁵⁾ − 5 a₅⁽⁵⁾).

Use the product rule for the slope. The code checks both the sixth-order variations and the seventh-order velocity and flux against direct complex-contour extraction from unexpanded local expressions. It samples five field events per leg plus the bounce. DOP853 with 16 spatial samples and Radau with 32 recover the previously calculated differential exit pair. They share lower-order inputs and the reduced action.

## What remains to bound

Write Y for the normalized carried and alternative rows, each through s². For q = Q(0) define F = ‖alternative − carried‖² − q² ‖carried‖². Sign F positively for expansion and negatively for kinetic. Its constant term vanishes. For each power in the signed polynomial divided by s, retain the constant and use the worst endpoint of each remaining monomial separately. On 0 < s ≤ 0.04 this gives lower bounds above 4.57 × 10⁻¹¹ for kinetic and 1.62 × 10⁻¹⁰ for expansion.

For both pairs ‖Y‖ is below 5.2 × 10⁻⁵ and the [quadratic form](EXIT-BUDGET.md) has operator norm below 4. A joint error bounded by 10⁻⁵ s³ changes F/s by less than 6.66 × 10⁻¹² by Cauchy–Schwarz. That accuracy would suffice. No such bound has been established. The rational checks take the printed decimals as centers, identify the equal alternative cubic coefficients, and do not enclose integration or background errors.

## Replay

Run `python quintic.py "$HOME/Code" absolute` with the [quintic dependencies](QUINTIC.md) and Git history. [Implementation](absolute_exit.py) · [Recorded output](absolute-exit.txt). Each history row contains the sixth-order coordinate and momentum pairs for modes two and four, then the normalized curvature and scaled slope at orders three, five and seven. Run `python absolute_sign.py` for the [rational sign check](absolute_sign.py) on the printed rows. No GPU required.

## Targeted review and additional checks

Claude Code Sonnet 5.5 reviewed the equations and code as text on the Pro. It challenged the omitted sixth-order axial scale, the distinction between curvature terms, numerical tolerances and the sign bound. This was neither an independent derivation nor a numerical replication.

- In proper axial phase the axial log scale E is homogeneous. An added sixth-order term in E multiplies only the fundamental gradient at order seven. Its projection on mode three vanishes by orthogonality. The contour test injects a coefficient 0.037 into E and checks the projected change directly.
- The scalar curvature in the action and the directional curvature readout are different quantities. The first drives the constraints. The latter projects minus the tensor second derivative minus twice the product of warp and tensor derivatives. The code samples that expression and its time derivative on 32 phase points with additional sixth-mode warp and seventh-mode tensor probes. It compares the projection to the displayed formula.
- The two integration results are compared with zero absolute tolerance and relative tolerance 3 × 10⁻⁶. This is a consistency check across algorithms, not a convergence theorem.
- The two-row matrix of F has entries (1−q², −1) and (−1, 1). Its squared Frobenius norm (1−q²)²+3 bounds its squared operator norm. The code checks that this is below 16, bounds each component of Y by the sum of its absolute endpoint monomials and checks the resulting joint norm against M = 0.000052. For ‖δY‖ ≤ Ls³ the two cross terms and the quadratic error give |δF|/s ≤ 4(2M+LS³)LS² with S = 0.04. L = 0.00001 is a proposed tolerance. One nonzero component suffices to keep the carried norm positive. No physical bound on L follows from these inequalities.
