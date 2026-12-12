# What a metric snapshot loses at the crossing

**Proposed extension to the axial manuscript.** In the gauge of the [directional draft](direction.pdf), a snapshot of the even spatial metric and its first time derivative can miss a whole state at a directional crossing. Adding the lapse still misses it. The longitudinal shift divergence recovers it. This obstruction occurs at a fixed finite wave number. It differs from the [odd high-frequency example](ODD-METRIC.md).

## The missing datum

Use the [joint solve](CANONICAL.md), with positions q = (ζ,χ), momenta per volume (u,w) and longitudinal shift divergence ξ. Hold q fixed. The linear map from changes in (u,w) to changes in the two velocities is

    V = [[D², Dδ], [Dδ, C+δ²]] / C,      det V = D²/C.

This follows from the lapse and velocity equations on page 5. The matrix is positive semidefinite. Its large eigenvalue tends to (C + δ²)/C at crossing. Thus the smaller singular value of this velocity block is asymptotic to D²/(C + δ²), with the denominator evaluated at crossing. This coefficient concerns this block in the displayed units, not the singular values of the entire snapshot map.

At D = 0 choose q = 0, w = 0 and u = 1 in model units. Then α = 0, both velocities vanish and ξ = 1. These data are legal because the joint determinant is nonzero. The state produces the same metric, velocity and lapse snapshot as the zero solution. The shift distinguishes them.

## How the state returns

A dot denotes one proper-time derivative. A star denotes evaluation at the crossing. The [evolution equations](UNIFORM.md) give ẇ* = δ*. Differentiating Cα = Du + δw − Gk²ζ + O(q) yields

    α̇* = (Ḋ* + δ*²)/C* > 0.

Both q and q̇ vanish there, so the derivative of the smooth position term vanishes. The sign follows from the [transverse crossing check](ANGLE-CERTIFICATE.md). Differentiating the metric equations gives

    ζ̈* = 0,    χ̈* = δ*(1 + α̇*),    ζ⃛* = 2 Ḋ* α̇* − δ* χ̈*.

For every off-axis direction δ* > 0, the plus polarization therefore returns at quadratic order in elapsed time. On axis the curvature returns at cubic order with third derivative 2 Ḋ*²/C*. Even arbitrarily near this initial instant, no finite multiplier of the initial metric-and-rate size alone can bound the later metric-and-rate size for all solutions. This is a loss of information in the chosen variables. It does not imply singular evolution, nor does it invalidate the endpoint table where both D values are nonzero.

[Mironov, Rubakov and Volkova, Eqs. 14–17](https://arxiv.org/pdf/1807.08361#page=6) already give a cubic solution at isotropic gamma crossing. We make no novelty claim for a cubic return or the regularity of crossing. The off-axis coupled return and the precise assumptions for reconstructing the state are the points to compare further.

## A single size measure for short and long waves

Fix positive μ and use κ = √(μ² + k²). For the calibrated cubic case, take the Euclidean size of

    (κq, q̇, α, ξ/κ)

in fixed model units on the constraint surface, where the lapse and shifts are determined. The choice of fixed positive unit conversions changes constants. For every nonzero comoving wave and any two times on the calibrated interval, this size at the second time is bounded by a common finite constant times its value at the first. The constant may depend on μ and the background. No uniformity as μ tends to zero or infinity is implied. No useful numerical value is asserted.

1. From the triangular joint inverse, ξ = u + O(q,α) and χ̇ = w + δα + O(q). Also ζ̇ = Δζ − δχ + Dα. The O terms are bounded linear forms independent of wave magnitude when α is kept explicit. Since κ ≥ μ, the tuple is uniformly equivalent to (κq, w, α, u/κ).
2. Let T bound the duration and c = exp(T sup |ℓ|), taking the supremum over time and direction. Integrating the wave equation for log k gives 1/c ≤ k(t)/k(entry) ≤ c. Fix a threshold k₀ > 0 once. For k(entry) ≥ c k₀, k stays at least k₀ throughout. Then κ and k are uniformly comparable. Apply the [high-frequency estimate](UNIFORM.md) to the equivalent tuple. Its auxiliary variable a differs from α only by a bounded position term.
3. Otherwise k ≤ c² k₀ and κ ≤ √(μ²+c⁴ k₀²). The joint inverse divides by C, uniformly positive, and the shift variables already include the wave factor. In (q,u,w) the generator has bounded coefficients polynomial in k², with no division by D or k. The tuple in step 1 is uniformly equivalent to (q,u,w) here, since κ has positive lower and finite upper bounds and α is a bounded linear form. The linear ODE bound on a finite interval finishes the proof.

To see boundedness directly, partition the quadratic action into a position block, a mixed block and the joint velocity and auxiliary block. The spatial curvature adds k² diag(F,−F) to the first and Gk² to the lapse–ζ entry of the second. In the other terms every derivative of a shift comes with the wave factor already included in its definition. Advection pairs an undifferentiated shift with a spatial derivative and hence has the same cancellation. Derivatives of frame vectors depend only on direction and the background. Thus the remaining blocks are independent of k magnitude. The joint inverse is smooth by the determinant test. Substitution into the first-order equations gives coefficients of degree at most two in k². See the [metric expansion](ADM-CHECK.md).

The argument covers arbitrarily small positive wave number. It says nothing about fixing the homogeneous gauge at k = 0 or uniformly controlling the undifferentiated shift ξ/k there. The size uses gauge-dependent data, not a detector observable.

## Reproduction

[Program](even_crossing.py) · [Numerical output](even-crossing.txt). Run `python -B even_crossing.py /path/to/bianchi-dhost-axial` with the [pinned dependencies](ADM-CHECK.md#comparison-with-the-transfer-code). The script solves for the crossing on the central seed, initializes the hidden state, checks the original probe solver's lapse and shift, integrates in both directions and compares symmetric differences at proper-time offsets 0.004 and 0.002 with the formulas above using Richardson extrapolation. The first finer offsets 0.0004 and 0.0002 suffered cancellation in the third derivative. The larger offsets reduced that discrepancy. These nine selected checks are internal numerical tests, not a proof of the all-direction claim.

[Augmented readout stress test](AUGMENTED.md) compares 162 gains across the two implementations.
