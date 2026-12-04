# Directional spectator power before the bounce

At the thermal benchmark pivot, a small prescribed axial shear produces a **−0.2924% axial** and **+0.1465% transverse** change in spectator power at the classical stop slice. This compares modes at equal physical wavenumber in the stop-slice orthonormal frame. It measures the anisotropic stretching between horizon exit and that slice. Keep the isotropic history fixed to first order in shear.

**History.** Use the [matched sharp history](../smoothing/results.json) with switch density fraction 10⁻¹², stiff equation of state 3, matched density 0.299599 unreduced Planck densities and the reference thermal pivot 0.05 Mpc⁻¹ (κ=2.28307×10⁻²⁷). Use classical Friedmann only up to ρ/ρc=10⁻⁸, where the omitted effective correction to H² is of that order. The pivot label uses the earlier isotropic thermal mapping; no anisotropic history beyond the stop is specified. The spectator is canonical, massless, minimally coupled, homogeneous and at rest in the background. Backreaction from perturbations is omitted.

**Observable and evolution.** The metric is −dt²+a²Σ exp(2βᵢ)dxᵢ² with Σβᵢ=0. The quadratic action for a Fourier mode is one half the time integral of a³[|δσ̇|²−a⁻²Σkᵢ²exp(−2βᵢ)|δσ|²]. Define N=ln(a_switch/a), ε=3(1+w)/2 and r=k/(a|H|). On either constant-w leg the mode obeys

    δσ_NN − (3−ε)δσ_N + r² Σ nᵢ² exp(−2βᵢ) δσ = 0.

Match the field and a³δσ̇ at the switch; a and H are continuous. Conserved a³β̇ᵢ gives βᵢ,N=e dᵢ exp[(3−ε)N] for d=(−1/2,−1/2,1), anchored by βᵢ(stop)=0. Thus e=0.001 gives ρ_shear/ρ_fluid=Σβᵢ,N²/6=2.5×10⁻⁷ at switch, 2.5×10⁻⁹ at stop. At fixed stop-frame k the dimensionless spectrum is k³|δσ|²/(2π²). The isotropic rms at the stop is 2.16629×10⁻⁶ reduced Planck masses.

**Initial state.** At r=100 on the dust leg (N=−109.016), β is already on its incoming constant plateau to exponentially high accuracy. For v=aδσ use the normalized contracting positive-frequency solution √(π|η|)/2 Hν⁽¹⁾(k_eff|η|), up to phase, with ν=(3−ε)/(2(ε−1)), k_eff²=Σkᵢ² exp(−2βᵢ,in). This is the asymptotic adiabatic vacuum including the dust pump. Moving preparation to r=200 changes the axial amplitude by 4.4×10⁻¹¹. Fixing the same *coordinate* wavevector while changing the physical ruler would instead compare different modes.

**Independent limit.** The pivot exits deep in dust (r_switch=3.41×10⁻²²), before appreciable time-dependent strain. Its growing superhorizon amplitude then scales as k_eff⁻ν. Writing μ for the axial direction cosine and B=β_axial,in/e=−0.9647392 from the elementary shear integral, the first-order power ratio is 1+2ν B e (3μ²−1)/2. The predicted axial slope is −2.9280800. Reversing shear in the full mode integration gives −2.9280842; halving the step gives −2.9280810. The linear response vanishes at μ=1/√3. A constant axial coordinate stretch of 0.31 with the covector transformed accordingly changes the amplitude by less than 4×10⁻¹⁴. Quadratic shear corrections to the mean expansion are omitted; finite-e ratios illustrate the linear response.

Run `python response.py` with NumPy and SciPy. [Numerical receipt](results.json). Agullo, Olmedo and Wilson-Ewing propagated coupled perturbations in anisotropic spacetimes to constrain a CMB power quadrupole. Our stop-slice spectator power lacks subsequent anisotropic propagation, entropy conversion, metric/tensor mixing and a radiation transfer to the sky. A later integrated strain can change the relation to a present-day ruler. [CMB anisotropy calculation](https://arxiv.org/abs/2206.04037)

## Comparing the analytic curve with the integrated modes

![Change in spectator power with direction at fixed final physical scale](directional-power.png)

Circles show the three full integrations. The curve uses the independently calculated linear response. At axial alignment 1, the finite-strain calculation gives −0.29238% and the first-order prediction gives −0.29281%. Their difference is 0.00043 percentage points. [Numerical values](directional-power.csv) · [Figure code](plot_direction.py)

On December 4 the Pro steward supplied the incoming strain tensor, the frozen-mode scaling and the final tetrad to three review tools, withholding the predicted coefficient and the measured shifts. Claude Code (Sonnet 5.5), Grok Bot (You Bot interface, underlying model unidentified) and Google Antigravity (Gemini 4 Hydrogen Extra High) recovered the same angular coefficient and opposite axial/transverse signs. Grok Bot doubled the coefficient in its first ν=3/2 specialization. Asked to evaluate a specific numerical pair, it corrected the specialization to −0.003 axial and +0.0015 transverse for eB=−0.001. These checks concern algebra under the supplied assumptions. Numerical convergence and the coordinate-change test are reported above.
