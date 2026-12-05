# A shared-coupling test of curvaton decay and oscillation onset

For a real scalar with interaction −yσψ̄ψ and one Dirac fermion, the vacuum width into bare-massless daughters is Γ₀ = y²m/(8π). At zero chemical potential and negligible daughter dispersion, the on-shell relaxation width is Γ₀ tanh(m/4T). The factor is 1−2f_F(m/2) from decay minus inverse decay. At finite daughter mass the vacuum phase-space and spin factor is [1−4mψ²/m²]^(3/2) above threshold. These formulae describe the on-shell channel for an approximately stationary plasma and neglect off-shell cuts and gauge dressing. [Thermal fermionic decay](https://arxiv.org/abs/1305.0267)

The same y generates a thermal force even when on-shell decay is shut. Let z=yσ/T. The Dirac thermal free energy in units of T⁴ is −2/π² ∫ dx x² ln(1+exp(−√(x²+z²))). Differentiating gives F′ₜ = y²σT² I(z), where I(z)=2/π² ∫ dx x² f_F(√(x²+z²))/√(x²+z²). At z=0, I(0)=1/6. The calculation evaluates both the force and the second derivative at finite z. Independent fourth-order differences of the free energy reproduce the two dimensionless derivatives to absolute error below 6 × 10⁻¹⁰. [Dirac free energy and high-temperature expansion, Appendix A](https://link.springer.com/article/10.1007/JHEP03(2021)130)

The reference history uses m/M = 2.266 × 10⁻⁹, Γ/m = 1.925 × 10⁻⁹ and initial σ/M = 0.01975, with M the reduced Planck mass. For gρ=106.75 the reference bath has T/m=11,357 at the assumed onset and T/m=0.4060 when H reaches the target width.

| Coupling choice | y | Thermal to vacuum force at onset | On-shell width to required width at the reference decay epoch |
|---|---:|---:|---:|
| Match vacuum width | 2.1994 × 10⁻⁴ | 1.0143 | 0.5482 |
| Match width with the Pauli factor | 2.9706 × 10⁻⁴ | 1.8206 | 1 by construction |
| Saturate the 10% thermal-force budget on the weak-coupling branch | 6.8318 × 10⁻⁵ | 0.1000 | 0.05289 |

The Pauli-matched coupling gives a thermal Hessian 1.698 times the vacuum mass squared at the specified onset field. At the specified field on that same slice the induced daughter mass is thousands of vacuum curvaton masses, although yσ/T is below 0.23. At the reference decay epoch the daughter mass at the oscillation peak is only 0.000462 m. The latter changes the phase-space factor by about 1.3 parts per million. These are field-amplitude diagnostics, not a calculation of particle production at early zero crossings.

The force kernel I(z) decreases with z. Using the smaller coupling for the y² prefactor and the larger coupling for I bounds the onset force from below throughout the interval between the two width calibrations. The resulting lower bound is 0.998 times the vacuum force at gρ=106.75. Varying gρ over the tested values 10.75, 106.75 and 110.25 leaves the bound above 0.98. As a separate conditional check, keeping the late Pauli-matched coupling while allowing a cooler early fermion bath would require its temperature to be at most 0.270 of the reference bath temperature at gρ=106.75 to meet the 10% onset budget. The calculation does not supply a mechanism for such a change in temperature ratio.

This equilibrium on-shell channel therefore cannot supply the target width while preserving the benchmark's weakly corrected vacuum onset. The finding is about the compatibility of that channel with that history. A calculation with a re-optimized background, a delayed fermion bath or additional thermal processes could produce a different history. A new acoustic transfer prediction requires following its energy and momentum exchange, thermal force perturbation and physical pivot normalization together.

Run `python yukawa/check.py` from the parent directory with NumPy and SciPy. [Protocol](protocol.md) · [Raw diagnostic values](results.json) · [Coupling comparison](yukawa-budget.png)

A blind Claude Code check on the Pro used first-party OAuth and reported `claude-opus-5-5`. It independently recovered the high-temperature force coefficient, the 0.548 net Pauli factor and a roughly nineteenfold shortfall in width at the 10% force limit. Its quoted yσ/T contained a unit conversion error. The direct dimensionless ratio is 0.16883 at the vacuum-width coupling and 0.22803 at the late Pauli-matched coupling. The finite-z quadrature and the independent free-energy differences above use these ratios. Codex ran and reproduced the numerical integrations locally.
