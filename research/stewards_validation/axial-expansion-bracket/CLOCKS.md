# Which clocks preserve the shared expansion zero?

**At either [certified coincidence](CROSSING.md), a third regular clock can destroy the zero.** In fact no smooth clock C(φ,X) with finite, nonzero C_X/C_φ of the same sign at both endpoints preserves it. This includes every regular affine mixture aφ + bX with ab ≠ 0. A specially tuned nonlinear clock can preserve it. The statement concerns the same wavenumber and the same background event pair throughout. Other zeros for other clocks are possible.

## What changes when the clock changes

Use the [linear axial sector](DERIVATION.md), with fixed background, a real nonzero Fourier mode, and future-directed unit normals. Compare the perturbation of the unscaled trace of extrinsic curvature of the clock surface. Every clock takes its own unperturbed value at the selected event. This changes the physical surface and its normal. It is distinct from just changing the coordinates used to describe one surface.

Write y = φ̇ > 0, p = ẏ in this note only, and a = C_φ, b = C_X at the endpoint. X = y²/2 on the background and δX = −y²α on field slices. Since Ċ = y(a + bp), a regular local graph requires a + bp ≠ 0. The proper-time displacement is

    T_C = −δC/Ċ = b y α/(a + bp).

Use the [normal-tilt formula](DERIVATION.md) δK_C = δK_φ + (3Ḣ − q)T_C. At either endpoint p ≠ 0, so T_C = bp T_X/(a + bp). Write F and K for the field and kinetic expansion rows pulled back to the same two-dimensional solution space. The expansion row for C is

    R = (a F + bp K)/(a + bp).

This formula uses endpoint derivatives only. It is unchanged by a regular relabeling C ↦ g(C), including one reversing the coordinate direction when normals remain future-directed. There is no requirement that X itself be monotone between endpoints.

## Necessary and sufficient condition

At the two-clock zero, Fₒ = λ_F Fᵢ and Kₒ = λ_K Kᵢ. The [direct interval calculation](DIRECT.md) gives positive gains and det(Fᵢ,Kᵢ) ≠ 0. Taking determinants in entry-then-exit order gives

    det(Rᵢ,Rₒ)     aᵢ bₒ pₒ λ_K − aₒ bᵢ pᵢ λ_F
    ─────────── = ─────────────────────────────── .
    det(Fᵢ,Kᵢ)       (aᵢ + bᵢ pᵢ)(aₒ + bₒ pₒ)

Thus the same-clock bracket vanishes exactly when the numerator is zero. The quotient is invariant under a common invertible change of the two solution coordinates. Reversing the order of just one determinant changes its sign.

For mixed endpoint gradients, the condition reads

    (bₒ/aₒ) pₒ λ_K = (bᵢ/aᵢ) pᵢ λ_F.

The [interval replay](clocks-output.txt) gives 0.19 < pᵢ < 0.20 and −0.25 < pₒ < −0.23 in both cases. The gradient ratios must therefore have opposite signs. A sign change alone is insufficient. For constant a,b the numerator is ab(pₒ λ_K − pᵢ λ_F), so only the pure directions survive. If one endpoint is pure, the determinant formula forces the other to be pure in the same direction. The exclusion uses the signs of the gains, independently of the small gain splitting.

## Two controls

**An untuned global clock.** In benchmark units choose C = φ + X, with the coefficient of X carrying the conversion units. The validated background integration checks |p| < 1 across the path, so Ċ > 0. For this clock the determinant quotient lies between −0.50 and −0.45 for each example. This is a normalization by the small entry determinant. It is neither a percent change in expansion nor a measured signal.

**A deliberately tuned global clock.** Since φ increases, define X_bg(φ) along the fixed background and hold this function fixed under perturbations. Take

    C = φ + h(φ)[X − X_bg(φ)].

On the background C = φ, dX_bg/dφ = p, a = 1 − hp, b = h and a + bp = 1 everywhere. The kinetic weight is w = hp. Choose wᵢ = 1/2 and

    wₒ = wᵢ λ_F / [(1 − wᵢ) λ_K + wᵢ λ_F].

Interpolate h smoothly between wᵢ/pᵢ and wₒ/pₒ. There is no division by p in the interior. The numerator vanishes exactly. Each choice is constructed for one background and one selected mode and then held fixed. It has no predictive status. This example establishes why the exclusion cannot cover all mixed clocks. Both controls refer to monotonicity on the unperturbed path and regular linearized slices.

## How much can the gain be tuned?

For the nonlinear construction, equate the two coefficients of the independent entry rows in Rₒ = λ Rᵢ. This gives

    (1 − wₒ) λ_F = λ (1 − wᵢ),     wₒ λ_K = λ wᵢ,
    1/λ = (1 − wᵢ)/λ_F + wᵢ/λ_K.

With 0 ≤ wᵢ ≤ 1 the gain stays between the two positive gains. For a strict mixture the corresponding h changes sign between endpoints. If arbitrary finite weights are allowed, the [strict gain separation](DIRECT.md) makes a stronger construction possible. Fix any finite real λ ≠ 0 and choose

    wᵢ = (1/λ − 1/λ_F)/(1/λ_K − 1/λ_F),
    wₒ = λ wᵢ/λ_K.

The same smooth interpolation works. Zero gain is impossible since the independent rows cannot cancel with coefficients that sum to one. The two measured expansion rows here are linear functionals on solution space. This argument does not require rescaling the output by hand.

The cost of tuning is large. For λ = 2, the incoming weight is (λ_F/2 − 1)λ_K/(λ_F − λ_K), about −70,000 in these examples. A fixed finite weight still allows a sufficiently small perturbation for this first-order argument. There is no uniform finite-amplitude guarantee as weights grow. The construction does not amplify a fixed physical observable. It changes the observable using prior knowledge of the desired transfer. The same prescribed function must be applied to every mode once chosen. No prediction for another mode follows.

## Manuscript recommendation

Keep the unmodified transfer tables. In a supplement, lead with the explicit untuned counterexample and state the mixed-gradient criterion. Explain the arbitrary-gain construction as a warning about selecting clocks after inspecting the solution. Reserve any phenomenological claim for a clock selected independently by a physical measurement prescription.

Pro Codex derived the criterion. Claude Code Sonnet 5.5 reviewed the affine and tuned arguments from supplied text, identified the weighted harmonic mean and stressed the circularity of choosing the clock after solving. The unrestricted gain construction and its symbolic check followed that review. No outside referee has verified them.

## Scope and replay

Run `python clocks.py` with [these versions](requirements.txt). It checks the algebra with SymPy and integrates the background with the [direct interval routine](direct.py). The gain hull is imported as a conservative numerical bound from the separate [gain replay](direct-output.txt). The script alone does not prove the two original zeros.

The broader relationship between slicing and gauge-invariant quantities is established in [Gauge-Invariant Variables on Cosmological Hypersurfaces](https://arxiv.org/abs/gr-qc/9804046) and [the relational treatment of geometrical clocks](https://arxiv.org/abs/1801.09630). [Test-field observers in inflation](https://arxiv.org/abs/1212.6029) give another context for clock-dependent evolution. Those settings do not verify this axial calculation. Priority for the restricted result is open. No preferred clock, covariant completion of the action, experimental sensitivity or cosmological evidence follows.

### Admissibility of the tuned clock

The endpoint criterion only requires local graphs. For the tuned example one can say more. On the compact background interval the validated flow keeps y strictly positive, including at the single bounce event φ = 0. Thus X_bg is single-valued. Extend the smooth background and the chosen finite h slightly beyond both endpoints. Along the entire background, ∂ₜC = y ≥ m > 0, spatial derivatives vanish and the squared norm of dC in signature (−+++) is at most −m².

Fix one finite wave number, one finite target gain, one smooth interpolation and bounded smooth perturbation profiles. Work on a single spatial period with a time buffer at the ends. For perturbations tending to zero in C² for the scalar and C¹ for the metric, C tends to its background in C¹, since X uses first derivatives. By uniform continuity, for sufficiently small amplitudes ∂ₜC > m/2 and the squared norm of dC stays below −m²/2 everywhere on the original domain. The implicit function theorem and strict time monotonicity give unique nearby graphs, using the buffer for endpoint displacements. This is a kinematic open-neighborhood statement for smooth perturbations. It proves neither nonlinear dynamical stability nor a useful finite amplitude for a given experiment. The neighborhood depends on the profiles and on h and its derivatives. There is no uniform bound over the gain family.

A follow-up Claude Code Sonnet 5.5 text review checked the unrestricted algebra and requested this interior qualification. One function constructed for one mode gives no guarantee for other modes. Accidental coincidences elsewhere are not excluded.
