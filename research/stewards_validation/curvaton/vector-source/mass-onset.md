# Can a common mass onset damp the entropy mode while preserving the background?

In the strict long-wavelength, frozen-mode limit, any deterministic homogeneous quadratic mass onset or field-independent linear friction gives the **same fractional transfer** to the curvaton and its perturbation. Starting with 0.02 M and requiring the same energy-equivalent background at oscillation forces unit perturbation transfer in this limit. The [undamped dust-bounce calculation](dust-bounce-transfer.md) instead requires |G| = 9.65666 × 10⁻⁷ at ρ_c = 0.41 m_Pl⁴. This compares reduced M and unreduced m_Pl as in that calculation.

## Exact proportionality and the finite-time exception

Write X=(s, ṡ/H₀) with s=σ/M, on a specified slice. On a fixed background both the homogeneous solution and its k→0 test perturbation satisfy the same linear homogeneous equation with time-dependent mass and friction. Their phase-space propagator is L. The homogeneous initial vector is S e₁, S = 0.02. For any differentiable, positive degree-one amplitude A, define the readout row R = ∇A(L S e₁) L. Euler's identity gives R₁ = A(L S e₁)/S. When the initial perturbation is proportional to e₁, its amplitude gain is exactly R₁. This holds across sign changes of the instantaneous field and includes kinetic energy through the norm A = √(s²+ṡ²/m²). On a fixed flat radiation slice ρσ = m² M² A²/2, matching the density variable in the [decay initialization](../continuous_decay.py). A phase-dependent conversion would require the additional first-order partial derivative of N with respect to initial phase.

At the finite exit time U=t/t_B=1000, the exact long-mode dust-bounce solution normalized to its asymptotic plateau has X=(α,β), with α=1/2+atan(U)/π=0.9996816902 and β=3/(2πU)=0.0004774648 using H₀=2U/[3t_B(1+U²)]. The zero-mode perturbation therefore has G=αR₁+βR₂. Holding the energy background exactly at 0.02 M fixes R₁=1 and requires

    −2093.73046 ≤ R₂ ≤ −2093.72641 .

This is a necessary cancellation in the dimensionless velocity coordinate, not a no-go for arbitrary transfer matrices. The Wronskian constrains the determinant; by itself it does not bound a particular matrix element. Other exit times or finite k change the required row. The statement concerns the free test field on the prescribed metric. Independent entropy/adiabatic mixing, perturbations in the clock that switches the mass, a shifted potential minimum or nonlinear field-dependent forces can break proportionality. Each needs new dynamics and matching. Simply retuning the starting field under a common gain of 9.65666 × 10⁻⁷ would require S ≈ 20,711 in reduced Planck units to end at 0.02. That changes the initial condition and demands a new energy-budget check. With the original background held fixed at 0.02, such a gain instead leaves a background near 1.93 × 10⁻⁸.

## One smooth-onset check

Join at U=1000 to an externally prescribed radiation era with continuous a and H, no impulsive spectator source and unchanged field and velocity. Let τ=H₀(t−t_exit) and H/H₀=(1+2τ)⁻¹. Fix m∞/H₀=1/3. For 0≤τ≤1 choose m²/m∞²=10τ³−15τ⁴+6τ⁵ and set it to unity thereafter. This gives continuous first and second mass-squared derivatives and H=m at τ=1. The homogeneous and perturbed fields evolve with ordinary Hubble friction and no other source. The example prescribes a uniform transition on this slice; it does not solve reheating. Initial perturbations are treated as infinitesimal test responses; the previously found Planck-density fluctuation is already too large to use linear δN numerically on the undamped branch.

| Readout | Background A | ΔA per unit plateau perturbation | Fractional fluctuation gain G/R₁ |
|---|---:|---:|---:|
| H=m | 0.01990354 | 0.99502751 | 0.99984975 |
| m/H=10.33 | 0.00580757 | 0.29038133 | 1.00000920 |

At H=m the measured row is (0.99517703, +0.35028303). This onset already moves the homogeneous energy amplitude 0.48% below the fixed decay benchmark. It supplies essentially no relative suppression. The later row shows dilution of both amplitudes. It is a diagnostic on another slice, not a replacement H=m decay initial condition.

The [solver](mass_onset.py) propagates both independent columns plus the physical incoming mode. It checks the matrix determinant against (1+2τ)⁻³ᐟ², both columns against the analytic zero-mass solution, and the linear energy readout against a symmetric perturbation of the background energy amplitude. Tightening the integration tolerance tenfold changes any entry by at most 1.9 × 10⁻¹¹. Run `python mass_onset.py` with NumPy and SciPy to regenerate the [numerical receipt](mass-onset.json).
