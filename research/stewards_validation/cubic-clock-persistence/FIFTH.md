# Which omitted terms can change the optimized result?

[Fourth-order calculation](FOURTH.md) · At the rounded two-surface optimum, changing one incoming scalar momentum reverses the sign of the first correction. The cubic coefficient stays fixed. A physical prescription for the incoming state remains open.

The [two-surface bound](TWO-SURFACE.md) concerns an ε³ coefficient. It does not yet give a reliable bound at finite wave amplitude. Here we identify what a higher-order calculation has to control. All equations below retain the axial symmetry, reflection origin, polarization labels and normalized proper phase of the manuscript. We assume the family respects transverse-axis exchange under ε → −ε, with odd tensor and even scalar expansions. More general incoming data require a separate ordering analysis.

## A term we can calculate now

On the field slice let a₁ and a₃ denote cubic tensor amplitudes of modes 1 and 3. Let b₃ be the fifth-order tensor amplitude of mode 3, and W₂,W₄ the fourth-order scalar amplitudes of modes 2 and 4. Projecting the exact normalized curvature difference −t″ − 2ζ′t′ onto mode 3 gives

    cubic      9a₃ + 2AZ
    quintic    9b₃ + 2Za₁ + 2AW₂ − 4AW₄.

Primes here mean proper-phase derivatives. The product of modes 2 and 3 feeds modes 1 and 5. It contributes nothing directly to mode 3. [Symbolic projection and numerical replay](fifth.py) keep the unknown terms symbolic. Use `python fifth.py refined` in the [paper replay environment](CLOCK-SPREAD.md).

For the nominal joint decimal witness, [two numerical integrators](fifth-output.txt) give 2Za₁ ≈ 2.040 × 10⁻⁵ at the bounce and 2.043 × 10⁻⁵ at exit. In isolation, this piece times ε⁵ matches the scale of 8.9052 × 10⁻¹⁴ times ε³ at |ε| ≈ 6.6 × 10⁻⁵. This is a diagnostic of one term. It is neither a cutoff nor a bound on the total fifth-order error. The paper's original zero-response preparation gives a different sign and magnitude. The calculation uses the paper's zero initial cubic fundamental. That fundamental was irrelevant to the cubic third harmonic but matters here.

## Conditional derivative after retuning

Set σ = ε². After division by ε³ suppose each signed-axis coefficient has a smooth extension

    fᵢ(x,σ) = cᵢ + Mᵢ x + σ gᵢ(x) + o(σ),

where x = (Z,P_Z,a₃,P₃) at entry. Hold every other choice of incoming data and clock prescription fixed. Require continuous first derivatives near the cubic optimum x₀. Write F,K,E for the **full** field, kinetic and elapsed outputs, with subscripts b and e for bounce and exit. Here K,E are not differences. Let m(σ) be the minimum of the worst absolute output near x₀.

The active signed outputs are F_b, −E_b, −F_e, −K_e, E_e. The inactive kinetic bounce value is strictly inside the bound. [Direct five-row checks](clock_budget.py) on [both interval maps](clock-budget-output.txt) verify that the matrix with signed slopes and a final column of −1 is nonsingular, with positive optimality weights. This uses the same dynamical enclosures as the earlier calculation but does not eliminate the cubic pair.

The five equalities continue to a smooth local branch by the implicit function theorem. The inactive gap and positive weights persist by continuity. To see why the branch minimizes locally, the five signed gradients span four dimensions and have a strictly positive convex combination equal to zero. Their maximum inner product with a unit direction is therefore positive in every direction and bounded away from zero by compactness. Small displacements increase the maximum to first order, uniformly in direction. For a global statement on a fixed compact control set containing x₀ in its interior, also require uniform convergence on that set. Uniqueness at zero gives a positive gap outside the local neighborhood. No global claim over unbounded controls at finite ε follows.

Differentiate the five equalities and weight them by the positive coefficients summing to one. The derivatives of the retuned inputs cancel. For the nominal map the result, with rounded weights and every g evaluated at x₀, is

    m′(0) ≈ −0.358252 (g_Eb − g_Fb)
             +0.141748 (g_Ee − g_Fe)
             −0.047381 (g_Ke − g_Fe).

The two cubic slopes translate each triplet independently, so the signed weights at each surface sum to zero exactly. This cancellation is algebraic and does not rely on rounded weights. Thus a correction shared by a triplet cannot move the optimum at first order. It can move the required preparation. The sum of magnitudes of the three displayed weights is below 0.548 on both enclosures. A sharper bound uses the largest pairwise spread at either surface. Since signed weights sum to zero separately at each surface, subtract each triplet's midrange before multiplying. The sum of the unsigned weights is one, giving a bound of one half the largest spread.

## What to compute next

With the same lower-order solution, an additional order-four time displacement Dₙ cos(nu) changes the fifth-order third harmonic by Dₙ times

    n = 2    9v/2 + (2H_perp − 9H_parallel/4) A
    n = 4    9v/2 + (−4H_perp + 9H_parallel/8) A.

The inverse phase map contributes −H_parallel Dₙ sin(nu)/n to the axial coordinate. The script tests modes 2, 4 and 6, with zero response for 6. These are variations around an existing graph. They omit the products of already-present second-order tilts, the shift, induced-distance terms and evaluation of evolving lower orders. A homogeneous second-order shift can affect mode 3 at fifth order. Pin the clock origins before doing this calculation.

The pure fifth-order tensor term enters all three slices at the same background point and cancels from their differences. The needed work is to determine the fourth-order lapse and embedding, then project each tilted metric consistently through fifth order. Bound the remainder separately. Without those steps neither the sign nor the size of the optimized finite-amplitude correction has been established.

**Follow-up.** [Fourth-order clock graphs](CLOCK-GRAPHS.md) now include the homogeneous displacement, nonlinear inversion, shift and normalized-distance corrections. The missing lapse dynamics enter the conditional derivative through six quantities.
