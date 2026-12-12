# Can we compare the two histories without predicting both ratios?

Yes, conditionally. In the [page 5 comparison](cubic-exterior.pdf#page=5), the quantity separating the two alternatives points almost exactly along their mean displacement from the carried state. This gives a sufficient test that allows a large shared error while demanding much better *absolute* precision on the difference.

**The test is still open for the exact dynamics.** For 0 < ε ≤ 0.2 the two approximate vectors below each tolerate errors of up to 70.709% of their respective lengths before the guarantee expires. The known seventh-order difference changes the second vector by at most 0.0458% relative to its leading term in the specified extension. This measures one correction only. Neither the common error nor the remaining differential error has been bounded.

## A comparison with two error scales

Let C, K and E be the actual exit pairs after removing ε³. Keep the same field event, proper phase, slope scaling, normalization and Euclidean norm. Set s = ε². For C nonzero, define

    A = (E + K)/2 − C
    B = (E − K)/s
    Q_E² − Q_K² = 2s (A · B) / ‖C‖².

This is an exact identity. Evaluate A₀ from the cubic and quintic rows of the [exit replay](exit-budget.txt). Take B₀ = D₅ + sD₇ from the [difference replay](exit-contrast.txt) with equal sixth-order scalar pairs at the cut. The shared cubic coefficient of E and K cancels exactly. Their tiny floating-point discrepancy must not be divided by s. The subscript 0 denotes the approximation, not evaluation at zero.

A sufficient test for Q_E > Q_K is

    ‖A − A₀‖ ≤ 0.70709 ‖A₀‖
    ‖B − B₀‖ ≤ 0.70709 ‖B₀‖.

For example at ε = 0.1 the allowed error on A is about 2.91 × 10⁻⁵, while that on E − K is only about 2.00 × 10⁻⁸. The latter must shrink with s. These radii use two separate balls. The [joint output margin](EXIT-BUDGET.md) instead allows unrelated errors in C, K and E in a single ball. The two percentages cannot be interchanged.

## Why the test works

For any vector, a ball of relative radius r < 1 can change its direction by at most arcsin(r), by the tangent triangle. If the angle between the two approximations is θ, independent relative errors r and t preserve positive dot product whenever

    θ + arcsin(r) + arcsin(t) < π/2.

This is sharp for unconstrained two-dimensional errors. Rotate the directions apart and project each center onto its new ray. At equality the projections are orthogonal. For equal radii the threshold is sin(π/4 − θ/2). The code constructs the tangent points and checks both sides numerically.

Both approximations have positive second component and absolute first component less than 10⁻⁵ times the second. These are linear inequalities in s and hold at both endpoints, so they hold on the entire interval. Thus θ ≤ 2 arctan(10⁻⁵). The test uses rational arithmetic on the recorded decimals, checking 1 − 2r² > 2m/(1+m²) with m = 10⁻⁵ and r = 0.70709. This proves the geometry for the stated numerical centers. Any integration error belongs inside the two error allowances.

## A missing degree of freedom

Add the same dimensionless sixth-order mode-four scalar momentum u to K and E at the cut, holding C fixed. Rematch each seventh-order tensor pair. The [order-shift response](EXIT-CONTRAST.md) is T = D₅ / ΔP₄ because the two alternatives have identical lower-order data and the original fourth-order difference is purely momentum with the induced tensor rematch. This changes both normalized exit pairs by s²uT through seventh order. The change cancels from B at this order but enters A.

As a scale check only, start from the proxy A₀, B₀ with the unknown mean seventh-order gap coefficient set to zero. The proxy dot product vanishes for

    u = −(A₀ · B₀) / [s² (T · B₀)].

This gives 2.31913 at ε = 0.1 and 0.145047 at ε = 0.2. These are separate algebraic examples. They demand a correction comparable to the entire mean gap, outside a controlled small-correction argument. They do not exhibit a sign reversal in a nonlinear solution. The common response leaves the leading ordering intact for any fixed finite u as s tends to zero.

## Reproduction

Run `python ordering_cone.py` beside the two recorded text files. [Source](ordering_cone.py) · [Results](ordering-cone.txt). This uses two solver outputs and both grids for the difference. It does not reintegrate the model. A nonlinear check should monitor the mean gap and the small difference directly, with a common normalization and an independent check that C stays nonzero.
