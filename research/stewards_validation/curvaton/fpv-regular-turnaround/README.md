# Local classical Einstein–scalar transfer at the dilute turnaround

Classical general relativity admits a regular, constraint-preserving evolution through the low-density turnaround of this two-field background. Its gauge transformation fails at H=0. More importantly, its transformed equations already **differ away from H=0** from the coupled mass matrix used in the released FPV calculation. The classical solution therefore supplies a useful comparison theory, without fixing a transfer rule for the published perturbation prescription.

### Classical equations and constraint

Use proper time, G=1, vanishing anisotropic stress, and metric ds²=−(1+2Ψ)dt²+a²(1−2Ψ)dx². Write d for the two Newtonian-gauge field perturbations, v for the background velocities, g for the potential gradient, J for its Hessian, and K=k²/a². The linearized momentum constraint and Klein–Gordon equations give

    Ψ̇ = 4π v·d − HΨ
    d̈ = −3H ḋ − (K I + J)d + 4v Ψ̇ − 2g Ψ .

The Hamiltonian constraint is KΨ + 4π[3H v·d + v·ḋ − (v·v)Ψ + g·d]=0. All evolved coefficients are finite when H vanishes. Initializing four independent d,ḋ combinations fixes Ψ on our entry slice, where v·v−K/(4π) is nonzero. The time integration never divides by this quantity. These are the longitudinal-gauge specialization of Eqs. (5), (8–11) in [Gordon, Wands, Bassett and Maartens](https://arxiv.org/pdf/astro-ph/0009131). Their Eq. (16) independently specifies the flat-gauge equation.

The background starts with the FPV bounce data. On the contracting branch at t=−10¹⁸ we choose classical Friedmann H consistent with the matter density, then evolve classical Raychaudhuri and both classical KG equations. Our illustrative local transfer spans t_turn±0.01T, T=10¹⁸, about the previously identified low-density event. This is separate from the high-density LQC bounce at t=0. The calculation uses the original released pivot and potential derivatives. [Background and source parameters](../fpv-prehistory/README.md)

### Finite solutions and off-root gauge test

Four classical Newtonian basis solutions cross t_turn=−2.049866785×10¹⁸. The full four-dimensional transfer in coordinates (dφ,dψ,T ḋφ,T ḋψ) is in result.json. Its determinant is 0.743811; these coordinates are not canonical momenta. For a small entry amplitude dφ=10⁻⁶ with the other three components zero, the potential Ψ runs from −1.57942×10⁻⁵ to −1.59116×10⁻⁵, passing through −1.58529×10⁻⁵ at the turnaround. The reported maximum dimensionless Hamiltonian residual for the unit basis is 1.86×10⁻¹². A deliberately inconsistent unit-metric seed gives −3.466 on entry.

For H≠0, Q=d+vΨ/H. On the subinterval t_turn+[0.005,0.01]T, we separately integrate Eq. (16) of Gordon et al., with M_GR=J−8π a⁻³ d(a³vvᵀ/H)/dt, using transformed entry data. The discrepancy in the exit state (Q,T Q̇) against the transformed Newtonian solution is at most 7.62×10⁻¹³ relative at the tighter tolerance. No flat-gauge variable was integrated through H=0.

### Mixed-term comparison

Expanding the derivative with v̇=−3Hv−g and Ḣ=−4πv² gives

    M_GR = J + 24π vvᵀ + (8π/H)(vgᵀ+gvᵀ) − (32π²/H²)(v²)vvᵀ .

For comparison, substitute pᵢ=a³vᵢ and the low-density limit 1/πₐ=−4π/(3a²H) into FPV Eqs. (27–31). The diagonal kinetic-square coefficients 18 give the same −32π² term. The mixed coefficient 9 gives −16π² in each off-diagonal entry. The gradient and Hessian terms agree in this limit. Each off-diagonal entry acts once in its corresponding field equation (FPV Eqs. 25–26). A second copy cannot be supplied by counting the symmetric matrix positions twice: they multiply different field equations. The released notebook defines one mixed frequency (line 103506) and inserts that quantity once into each of the two equations (lines 103640 and 103692). [FPV equations](https://arxiv.org/html/2509.06148v1#S3) · [Exact notebook revision](https://github.com/EFrion/Quasi-Dust-Ekpyrotic-Bouncing-Model/tree/59aacf3139232cb057f04fbb81ad052b6ed015db)

At t_turn+0.01T the computed T²M₁₂ is −5337.46 in canonical GR and −2875.39 using the published prescription, with ρ/ρc=2.23×10⁻⁴⁰. The code evaluates the sine and cosine replacements directly as a separate check. In the one-moving-field limit the mixed discrepancy vanishes; both velocities are nonzero on this benchmark.

At a simple turnaround, x=t−t_turn, n=v/|v|, and a generic smooth Ψ gives Q∝n/x. In the leading field equation this requires (2I+D)n=0 with D=lim x²M. GR gives D=−2nnᵀ. FPV retains the diagonal entries but halves the mixed ones. For n=(−0.960680,−0.277656), the residual norm is 1.78×10⁻¹⁶ in GR and 0.266739 in FPV. Direct samples at positive and negative offsets approach the FPV value. This obstruction concerns the generic nonzero-Ψ pole; it does not rule out special solutions, an alternative action with its own constraints, or a regular physical theory in another set of variables.

Run `python check.py` with NumPy/SciPy in this checkout. Two DOP853 tolerances test the transfer and gauge comparison. The frozen paper and the published FPV amplitude are outside this local calculation.
