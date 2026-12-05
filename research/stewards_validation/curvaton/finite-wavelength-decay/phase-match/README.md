# Finite-wavelength decay after a coherent curvaton onset

At the protocol lower edge k t_B/a_B=0.0003, the total uniform-density curvature per unit initial plateau perturbation is **126.53092** at H=Γ, **5.85529** at H=0.1Γ and **−0.20454** at H=0.02Γ. At k→0 the late result **26.959187** agrees with the [independent phase-resolved homogeneous δN derivative](../../phase-resolved-decay) 26.959175 to 0.000013. Unlike the [immediate-fluid control](../README.md), this calculation retains both components of the inherited perturbation during the early oscillations. The transfer normalizations of those two experiments differ.

**Matter model and slice.** In conformal Newtonian gauge both metric potentials equal Φ. Use a canonical quadratic curvaton and a thermalized perfect radiation fluid. Choose the covariant damping that adds Γ times the radiation-rest-frame field derivative to the proper-time Klein–Gordon equation; the radiation receives the opposite stress divergence along the field gradient. At first order the background field has no spatial gradient, so the velocity of that rest frame does not enter the scalar friction perturbation. The averaged transfer goes along the dust four-velocity. This specifies the microscopic transfer model used here. No shear stress, collisionless radiation, perturbations of Γ or independent adiabatic mode are included.

Initially the background H=m. The scale factor and radiation density are fixed. Set Φ=δρᵣ=0 on this flat slice. In the [upstream dimensionless variables](../../phase-resolved-decay/results.json), s=σ/M, v=ds/d(mt). For **one unit infinitesimal plateau perturbation** use u=δs=0.98757119 and w=δv_proper=−0.12158516, alongside (s,v)=(0.01975371,−0.00243757). Define Uᵣ=ℋθᵣ/k² with a smooth k→0 limit. Radiation's initial momentum is fixed by the energy and momentum constraints: Uᵣ=−[(su+vw)/3+vu]/(4R) with h=H/m initially unity and R=ρᵣ/(3M²m²). It is generally different from the field velocity. A different relative-velocity mode is a different experiment.

**Coherent evolution.** Dots below denote derivatives in mt, d=Γ/m and ℓ=k/(am). The homogeneous system has h²=R+(s²+v²)/6 and Ṙ=−4hR+dv²/3. Evolve the proper velocity variable w=u̇−vΦ, avoiding division by v at turning points. With radiation density contrast δᵣ the coupled equations are

    u̇ = w+vΦ
    ẇ = −(3h+d)w−(1+ℓ²)u+3vΦ̇−(s+dv)Φ
    Φ̇ = −hΦ+vu/2+2R Uᵣ/h
    δ̇ᵣ = −4ℓ²Uᵣ/(3h)+4Φ̇ + d[2vw+v²(Φ−δᵣ)]/(3R)
    U̇ᵣ = (h+ḣ/h)Uᵣ+h(δᵣ/4+Φ)+d[3hvu/4−v²Uᵣ]/(3R).

The Einstein energy constraint uses δρσ/(3M²m²)=(su+vw)/3. The momentum constraint uses (ρσ+Pσ)Uσ/(3M²m²)=hvu/3. The fiducial normalized Hamiltonian residual throughout coherent evolution stayed below 3×10⁻⁹, with normalization one plus the sum of absolute term magnitudes. Perturbations are tangent solutions and require multiplication by a sufficiently small physical amplitude.

**Matching.** At a fiducial positive maximum, average over one symmetric proper-time cycle (mt offset ±π) on the common Newtonian time coordinates. Remove leading secular dilution with a³ for scalar energy, density perturbation and momentum; use a⁴ for radiation. The dust velocity is Uc=h⟨a³vu/3⟩/⟨a³ρσ/(3M²m²)⟩. This retains the cycle momentum even though v vanishes at the central instant. Average Φ and the radiation state, then project the small radiation-velocity mismatch onto the Hamiltonian constraint. At the 200th maximum the correction to Uᵣ was about 10⁻⁷ per unit plateau perturbation. Continue with the coupled Einstein–dust–radiation system of the adjacent benchmark. Read ζ on the background H/Γ epochs using the total uniform-density combination −Φ+δρ/[3(ρ+P)].

Moving the match from 100 to 200 oscillations changed the lower-edge results by 0.000198, 0.000021 and 0.000010 at the three epochs. Tightening both solvers fivefold changed them by less than 7×10⁻⁷. The mode starts at k/(aH)=0.00779. Dust averaging at the late handoff assumes m≫H, k/a≪m and a slowly varying envelope; convergence with matching time tests these approximations on the modes shown. The k=10⁻⁹ control stays superhorizon and gives 26.959196 at the last epoch. This is a finite-wavelength transfer on the specified expanding radiation/curvaton system. The incoming covariance and a cosmological pivot mapping remain separate inputs.

[Code](match.py) · [Both constraint residuals, density and velocity handoffs, all epochs and tolerance checks](results.json).
