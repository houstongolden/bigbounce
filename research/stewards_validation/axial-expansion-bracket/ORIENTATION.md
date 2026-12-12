# Which changes move the crossing?

[Return to the benchmark](README.md) · [Expansion equations](DERIVATION.md)

Keep the same two correction polynomials and both local choices of endpoint surfaces. Reverse the shear eigenvalues from (−s,−s,2s) to (s,s,−2s) at fixed incoming shear fraction ε. The scalar background and the mean expansion are unchanged because their equations involve s². The longitudinal scale and D change. This operation is distinct from reversing the sign of the wavevector.

## Same endpoints, opposite shear

For each sign the interval test uses the entire calibrated seed interval with that sign. The normalization w is positive, since both numerator and denominator shear in w = |Hᵢ|s/sᵢ have the same sign. The interval guard requires each shear box to exclude zero. All other regularity, sensitivity and endpoint sign tests use the same equations as the positive branch.

| Correction | Endpoint choice | Positive branch r | Negative branch r | Relative shift in parts per million |
| --- | --- | ---: | ---: | ---: |
| Mixed | φ | 0.4559984563 | 0.4559963471 | 4.63 |
| Mixed | X | 0.4331558648 | 0.4331540823 | 4.12 |
| Cubic | φ | 0.3823343995 | 0.3823326374 | 4.61 |
| Cubic | X | 0.3669306910 | 0.3669291646 | 4.16 |

These are point estimates at the central seed. The last column is a decrease relative to positive shear. See the [positive](certificate.txt) and [negative](reverse.txt) enclosures for the bounds at 1%. The simple roots are separated in each pair.

## Predicting the difference from the isotropic limit

Let σ = sign(s)√ε and x=r². Assume a smooth regular family at fixed field endpoints, with nonzero Hᵢ and nonzero ẏ at each kinetic endpoint. This is local asymptotic analysis. The mathematical continuation to x=0 uses the finite-mode equations. All quantities on the right of the following expansions without an explicit σ argument use the isotropic trajectory. Define I(t) = ∫ᵢᵗ w dt and Q = q₀ at isotropy. Since s/w = σ/√(1+σ²), and the mean quantities are even in σ,

    Δ = 3wσ + O(σ³),   D(σ) = D − wσ + O(σ²),
    q₀(σ) = Q (1 − 4Iσ) + O(σ²).

The last equality integrates the longitudinal expansion H+2s. At an endpoint let S denote its value at x=0 and zero shear. Along x=O(σ²), τ has no linear correction even for the kinetic surfaces. Thus S(σ) = S + w² S² σ + O(σ²). Write

    x = aσ² + bσ³ + O(σ⁴),    h = h₂σ² + h₃σ³ + O(σ⁴).

Here b is an expansion coefficient, unrelated to the braiding coefficient in the action. The square of Dwh−Δ²−Gq enters at order σ⁴. Matching the σ² terms in the ratio equation and at both endpoints gives

    ḣ₂ = FQa/w − 27w,    h₂|end = S(9w² + GQa),
    B = ∫ FQ/w dt + SᵢGᵢQᵢ − SₒGₒQₒ,
    a = [27Iₒ + 9(Sₒwₒ² − Sᵢwᵢ²)] / B.

For B and a positive the local root in x follows by the implicit function theorem. To find the odd term, solve for z, the part of h₃ obtained with b set to zero,

    zᵢ = Sᵢ²wᵢ² (9wᵢ²+GᵢQᵢa),
    ż = −4IFQa/w − 6wh₂,
    b = [Sₒ²wₒ²(9wₒ²+GₒQₒa) − 4IₒSₒGₒQₒa − zₒ] / B.

Terms linear in b give precisely B in the residual. For a smooth branch the even contributions cancel in the difference of square roots, giving

    r(positive) − r(negative) = (b/√a) ε + O(ε²).

The code obtains a and b without fitting finite-shear roots. For the four cases the relative discrepancy of the leading difference falls from about 1% at ε=0.01 to about 0.01% at ε=0.0001. These numerical comparisons do not certify a remainder constant.

## Changing the exit

Hold entry fixed and displace the background exit field. For local X choose the constant-X surface through each displaced exit. The two-column results for positive shear are

| Exit offset | Mixed φ | Mixed X | Cubic φ | Cubic X |
| --- | ---: | ---: | ---: | ---: |
| −0.001 | 0.454061 | 0.463979 | 0.378741 | 0.385215 |
| 0 | 0.455998 | 0.433156 | 0.382334 | 0.366931 |
| +0.001 | 0.454340 | 0.337295 | 0.385137 | 0.299440 |

The X root lies above the field root at the earlier sampled exit and below it at the reference and later exits. This rules out treating the sampled ordering as a general clock hierarchy. The displaced comparisons are numerical only. They do not establish uniqueness there, a continuous connecting branch or an observable signature.

## Reproduction and failed control

Use the [same dependencies](requirements.txt). In this folder run

    python reverse.py
    python sensitivity.py > offset.jsonl
    python orientation.py > orientation.jsonl
    python crosscheck.py

The [two-column solver](sensitivity.py) uses the pinned paper code. The [separate ratio solver](orientation.py) obtains the background by differentiating the Friedmann constraint and solving with Raychaudhuri in [signed_background.py](signed_background.py). Both use SciPy DOP853 and share the physical assumptions. The latter solver caps field steps at 0.0005 for the ratio calculation. Without this cap it returned 0.4559982719 for the positive mixed field root and 0.4559961627 for its negative counterpart. Both values missed the narrow enclosures by a common shift that nearly canceled in their difference. A comparison of the difference alone would have missed the error. With the cap the largest absolute difference between the two root estimates over all 24 comparisons was below 7.84 × 10⁻¹¹. The separate floating-point code is not a second interval proof.
