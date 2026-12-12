# How precisely must the wave and the clock be aligned?

The [instantaneous zero](LAPSE-RESPONSE.md) is specific to axial propagation. For a short symmetric time average of the axial lapse, one can recover a nearby zero by adjusting both the center time and wave magnitude. The leading center shift is common to the two corrections on the same background. These statements concern a linear response on uniform-field slices. They do not establish a detector signal.

## Angular and timing errors

Here q is the squared **physical** wave number, including both momentum components. Let z = sin²θ for the instantaneous physical angle to the symmetry axis, δ = 3sz/2 and D = H − s + δ − b/2. Use the raw even half-momenta per volume u,w of the [metric expansion](ADM-CHECK.md), distinct from a boundary-adjusted convention. At any time the momentum coefficients of Cα are D and δ. At D = 0 the full row is

    Cα = −(Gq + 9s² − δ²)ζ + δ[(δ − 3s)χ + w].

To obtain it, take the lapse row of the inverse joint block and multiply by the momentum source minus the mixed position block. Substitute the background lapse constraint before setting D = 0. The [symbolic check](lapse_alignment.py) performs these operations directly on the unreduced quadratic form.

On the positive shear interval, δ is nonzero off axis. No retuning of wave magnitude or time can make this row vanish for all states there. A particular state can still give zero. For example at fixed positions and unit w increment the response in Cα is δ. Doubling the angle from 1° to 2° at the respective crossings changes it from 8.098 × 10⁻¹⁰ to 3.238 × 10⁻⁹ on the central trajectory. At the axis use a fixed meridional limit. Both tensor polarizations decouple from the scalar lapse there.

On axis, the u coefficient vanishes only at the D crossing. The remaining condition is q = −9s²/G. At that point the Jacobian of the ζ,u,w coefficients of Cα with respect to q, proper time and z has rows

    (−G, *, *),    (0, Ḋ, 3s/2),    (0, 0, 3s/2).

The determinant is −3sG Ḋ/2. Here Ḋ is the first time derivative on axis. The z derivative is one-sided. In the physical angle the leading w response is quadratic, not linear. At fixed comoving momentum the first row also picks up physical redshift. The u response still begins with Ḋ times the timing offset. Smooth invertible changes of state basis preserve vanishing of the whole row but can change its components.

[Proper-time results](lapse-alignment.txt) use an independently assembled metric Hessian and central background. The program solves the full even velocity and auxiliary block at seven angles for each correction. The direct axial squared wave numbers agree with the analytic values within 3 × 10⁻⁷ relative. Six centered timing differences test Ḋ. A Sonnet 5.5 text review flagged wave convention, clock drift and the axial boundary. Its suggested zero in the u-row angular derivative would omit ∂D/∂z = 3s/2. The determinant is unaffected.

## What changes under averaging?

Keep the wave axial. Set Q to its physical squared wave number at the original crossing time t₀. During propagation q(t) = Q exp[−2∫ℓ dt] with the integral starting at t₀. In the axial manuscript's momentum convention let x = (ζ,u), ẋ = Mx, and let P(t,c) be the propagator from center c to t. Write the lapse row as a = (−J,D)/C with J = Δ(D+Δ)+Gq and Δ = 3s. For half-width h define the mean lapse row acting on x(c),

    R(Q,c,h) = (1/2) ∫ from −1 to 1 of a(c+hr) P(c+hr,c) dr.

This is the unweighted proper-time mean of the lapse perturbation. Averaging δX instead inserts a factor −2X(t) inside the integral and can change the timing correction. At h = 0 the response reduces to a(c). At the axial zero the determinant of its derivative in (Q,c) is −G Ḋ/C² ≠ 0. Smooth dependence and the implicit function theorem give a unique nearby solution for Q and c for sufficiently small h. The local claim assumes a continuous choice of comoving magnitude and an interval inside the background domain. It does not guarantee a solution on a discrete spectrum, for an arbitrary window, or with only one adjustable parameter.

The symmetry makes the solution even in h. Write c = t₀ + c₂h² + O(h⁴), Q = Q₀ + Q₂h² + O(h⁴). Since a vanishes at the original point the window correction is (ä + 2ȧM)h²/6 there. At D = J = 0 the axial generator has M₁₂ = 0, M₂₂ = −Δ − 3H, M₁₁ = Δ and M₂₁ = Fq − Δ². It follows that

    c₂ = −[D̈/Ḋ − 2Ċ/C − 2(Δ + 3H)]/6
    G Q₂ = −J̇ c₂ + [−J̈ + 2J̇(Ċ/C − Δ) + 2Ḋ(Fq − Δ²)]/6.

Time derivatives here follow fixed comoving momentum. The first formula depends only on the background. The second retains the curvature correction. For a small nonzero h, the original fixed settings generically leave a residual of order h².

## Numerical challenge

[Code](lapse_window.py) · [Results](lapse-window.txt). Run `python -B lapse_alignment.py` and `python -B lapse_window.py` using the [proper-time dependencies](PROPER-REPLAY.md). For each model the second script integrates two independent state columns on each side of the window center, solves both mean-row equations with 16 Gauss–Legendre nodes and checks with 32. The zero tests normalize the two components by 9s₀²/C₀ and 0.001 Ḋ₀/C₀. All 14 positive solutions from h = 10⁻⁵ through 10⁻³ have normalized residual below 10⁻⁹. This is a quadrature and integration check, not a validated finite-width enclosure.

| Correction | Predicted c₂ | Predicted Q₂/Q₀ | Fitted Q shift divided by Q₀h² at h = 0.0001 |
| --- | ---: | ---: | ---: |
| Cubic | 1.299760 | 5.519064 | 5.519065 |
| Mixed | 1.299760 | 30.000022 | 30.000037 |

The predictions use finite differences of the background coefficients separately from the window root solve. Numbers are in the reconstruction's proper-time units. The text review preceded the window calculation. External review, physical preparation and priority remain open.

## Does the chosen quantity change the answer?

Replace the integrand by W(t) a(t) P(t,c) for a smooth scalar weight nonzero near t₀. After division by W(t₀), the order-h² contribution gains (Ẇ/W)ȧ/3. At the zero this is parallel to the derivative with respect to c. Consequently

    c₂(weighted) = c₂ − Ẇ/(3W),      Q₂(weighted) = Q₂.

A smooth nonzero normalization of the whole row cannot affect its zeros. This is a local statement at second order. It does not establish invariance of higher coefficients or allow independent weights for each state component.

For the proper-time average of δX the weight is proportional to X. On the central trajectory the predicted center coefficient changes from +1.299760 to −0.055053. Four additional solves, both models at half-widths 0.0001 and 0.0002, reproduce the sign change and the two leading fractional Q shifts to within 10⁻⁴ relative. The script normalizes the kinetic weight to X(t)/X(t₀). Thus the instantaneous equivalence of the two zero conditions does not extend to the clock center of their finite averages.

[Fixed initial time and general kernels](WINDOW-FIXED.md) gives the local obstruction to cancelling both averages at one setting and tests the residual directly.
