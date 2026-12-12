# Testing the coincidence directly in two variables

The two coordinates are entry wavenumber ratio r and exit field offset u. The observable for each clock is the determinant of its entry and exit expansion rows acting on the **same** two initial columns at the bounce. Its vanishing is equivalent to a zero unequal-time bracket, up to the nonzero canonical normalization. The two determinants together define a function from a rectangle to the plane.

## Independent steps and shared assumptions

Use the differentiated Friedmann background and the interval integrator of [direct.py](direct.py). Retain the positive-shear calibration enclosure. Enclose the incoming normalization independently by checking that Hᵢ² exp(2lᵢ) lies inside the supplied interval for Q at the bounce. The earlier numerical guesses set the centers only. This test never uses an assertion that either zero exists or that the two zero curves cross.

Instead of evolving the ratio h, evolve two linear basis columns and their derivatives with respect to r. Since d = 3s and w both scale inversely with volume, v = m − (d/w)ζ is a constant change of momentum coordinates. It removes a cancellation in the expansion trace. In the notation of [the reduction](DERIVATION.md), set B = d² + Gq here, with q = Q exp(−2l) r². Then

    d(ζ,v)/dφ = K (ζ,v),
    K = [[L,M],[J,−L]],
    L = (d − DB/C)/y,   M = D²w/(Cy),
    J = (Fq − 3d² − B²/C)/(wy).

For the fundamental solution U with U(0) = I, the derivative V = ∂ᵣU satisfies V′ = KV + (∂ᵣK)U with V(0) = 0. Both columns are propagated backward to entry and forward to exit. The lapse is (Dwv − Bζ)/C. The field trace is −wv − 3bα/2. Add (3Ḣ − q)yα/ẏ for the local kinetic trace. Differentiate the whole expression at each endpoint. The exit derivative with respect to u uses the field rates at exit and holds the incoming rows fixed.

## Contraction test

Normalize the rectangle to the closed unit square in the maximum norm, with z = 0 at its center. Let f(z) be the pair of row determinants. Compute f(0) separately. Enclose the normalized Jacobian Jf on the whole rectangle using the variational columns for the first coordinate and first-order series for the second. The code checks the endpoint denominators and the regular bulk flow. The positive incoming normalization is constant for each fixed background.

Let P be the inverse of the midpoint Jacobian. Check that its defining determinant excludes zero. For each row i, bound

    |(P f(0))ᵢ| + Σⱼ |(I − P Jf)ᵢⱼ| < 1.

The integral mean-value formula puts z − P f(z) strictly inside the square. The same row sums bound its Lipschitz constant strictly below one. The contraction theorem gives exactly one fixed point, hence exactly one simultaneous zero, in that rectangle. This argument is local. Exclusion of additional roots elsewhere in the wider strip still requires the [moving-exit argument](COMMON.md).

## Replay

In the [pinned Python environment](requirements.txt), run

    python crossing_algebra.py
    python crossing.py

The first script checks the shifted generator, its radial derivative and the trace against the original two-column equations symbolically. The second integrates from scratch. The inputs are the following centers, each with half-widths 9 × 10⁻⁷ in r and 9 × 10⁻¹⁰ in u.

| Correction | Center r | Center u |
| --- | --- | --- |
| Mixed | 0.455771615 | −0.0005582964 |
| Cubic | 0.380749060 | −0.0005580917 |

At a fixed point the displacement z equals −P f(0) + E z for an E in the interval matrix I − P Jf, by integration along the segment from the center. Four interval applications starting from the whole square enclose the displacement more tightly. Each application uses the original full-box Jacobian. No floating-point residual tolerance enters the proof.

The inputs and tools shared with earlier work include the reduced action, endpoint definitions, shear calibration, Python and Arb arithmetic. Pro Codex implemented both proofs. The local result provides a second method for testing the mathematical claim. Independent authorship, a different numerical backend, novelty and observational interpretation remain separate questions.

## Results and numerical caution

[Full replay](crossing-output.txt) gives maximum-norm contraction bounds below 0.000331 for mixed and 0.000454 for cubic. Both normalized image radii are below 0.031. The following intervals round the refined bounds outward.

| Correction | r | u |
| --- | --- | --- |
| Mixed | (0.45577161502194, 0.45577161502229) | (−0.000558296401699, −0.000558296401658) |
| Cubic | (0.38074905951344, 0.38074905951377) | (−0.000558091673086, −0.000558091673038) |

The original double-precision root estimates differ from these by up to about 1.3 × 10⁻¹¹ in r. In a scratch copy of this folder, apply `patch -p1 < tighter.patch` and run `python common_check.py` to repeat the [tighter tolerance check](tighter-output.txt). Both offsets and the cubic r then lie inside the full replay bounds. Mixed r from the field equation is still about 4 × 10⁻¹⁴ above the interval upper endpoint. Near equality of the two floating-point roots alone is insufficient to validate those digits. Use interval bounds for numerical claims.

For the methods paper, retain the clock dependence as the main point. State that there is a locally unique coincidence in each example and that the [gains still differ](DIRECT.md). Put coordinates, conditioning and proofs in the supplement. The digits quantify integration error within the model and give no estimate of physical uncertainty.
