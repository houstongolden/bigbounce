# Finite-wavelength transfer through continuous curvaton decay

At the lower protocol edge k t_B/a_B=0.0003, the total uniform-density curvature per unit initial dust-density contrast is **0.412297** at H=Γ, **0.017355** at H=0.1Γ and **−0.001104** at H=0.02Γ. This is an acoustic, time-dependent subhorizon transfer. The long-wave control reaches **0.203419** at the last epoch. A single final homogeneous δN derivative cannot reproduce the finite-wavelength evolution.

**Background and initial slice.** Start the *fluid benchmark* when fiducial H=m, using the [measured exit energy and fixed radiation](../phase-resolved-decay/results.json). In units of 3M²m² the initial densities are 0.0000660251551 and 0.999933974845; Γ/m=1.92469336×10⁻⁹. Decaying pressureless dust transfers Qʳμ=+Γρ𝑐u𝑐μ to an instantly thermalized perfect radiation fluid and the opposite to dust. This assumes no radiation anisotropic stress or free streaming. Vary only the initial dust density on a flat, fixed-radiation slice. In Newtonian gauge choose Φ=0 there, δ𝑐=1, δᵣ=0 and zero relative velocity. The Hamiltonian and momentum constraints fix the common initial velocity potential. The unit density contrast denotes the derivative with respect to its amplitude at zero; physical perturbations must be small enough to stay linear. This particular flat-slice initialization specifies the initial curvature derivative as well; it is not a unique primordial isocurvature solution.

**Equations.** With ds²=a²[−(1+2Φ)dη²+(1−2Φ)dx²], θ is the Fourier velocity divergence. Write Uᵢ=ℋθᵢ/k², K=k²/ℋ², d=Γ/H, C=Ω𝑐, R=Ωᵣ, L=d ln ℋ/dN=1−(3C+4R)/2. A subscript N means d/d ln a. The background densities obey (lnρ𝑐)ₙ=−3−d and (lnρᵣ)ₙ=−4+dC/R. The linear equations in these variables are

    Φ_N = −Φ + 3(C Uc + 4R Ur/3)/2
    δc_N = −K Uc + 3 Φ_N − d Φ
    δr_N = −4K Ur/3 + 4 Φ_N + d C/R (δc−δr+Φ)
    Uc_N = (L−1) Uc + Φ
    Ur_N = L Ur + δr/4 + Φ + d C/R (3 Uc/4−Ur).

The lapse term accounts for decay per unit dust proper time; daughter momentum is injected with the parent velocity. These are the perfect-radiation monopole/dipole equations for this choice of transfer four-vector. [Decaying-fluid perturbations and gauge conventions](https://doi.org/10.1088/1475-7516/2016/08/036)

Initially Uc=Ur=−C/(3C+4R). U has a regular k→0 limit. The diagnostic Hamiltonian residual is KΦ+9(C Uc+4R Ur/3)/2+3(Cδc+Rδr)/2. We divide its magnitude by one plus the sum of the three absolute term magnitudes. The reported gauge-invariant quantity is ζ=−Φ+(Cδc+Rδr)/(3C+4R).

| k t_B/a_B | ζ at H=Γ | ζ at 0.1Γ | ζ at 0.02Γ |
|---:|---:|---:|---:|
| 0 | 0.177762 | 0.203346 | 0.203419 |
| 10⁻⁹ | 0.177762 | 0.203346 | 0.203419 |
| 0.000003 | 0.199898 | 0.297947 | −0.193471 |
| 0.0003 | 0.412297 | 0.017355 | −0.001104 |
| 0.003 | 0.435035 | 0.020601 | −0.000081 |

The separate-universe check independently integrates locally perturbed Friedmann backgrounds at four initial density offsets and takes a fourth-order derivative of their expansion to each fixed H. The k→0 solution agrees within 10⁻¹⁰ at all epochs. Across eight wavenumbers the maximum normalized constraint residual was below 9×10⁻¹². Tightening tolerance twentyfold and halving the maximum integration step changed the reported ζ values by less than 2.2×10⁻⁹.

**Range of the test.** We require k/(aH)≤0.1 at initialization; the protocol upper edge 0.03 has k/(aH)=0.779 and is excluded. Tested finite modes have k/(am)≤0.078 initially, decreasing thereafter. Neglect of scalar gradient pressure is an effective dust approximation requiring k/(am)≪1 and pressure frequency k²/(a²m) small compared with H on the scales of interest. Since H=m initially, time averaging over the oscillator itself is uncontrolled at the start, improving as m/H grows. The [phase-resolved homogeneous calculation](../phase-resolved-decay) quantifies this early sensitivity. Its derivatives and decay times do not apply to this dust calculation. This test supplies no phase-resolved finite-k transfer, sky spectrum or bounce inference.

[All eight modes, horizon ratios, epochs and convergence](results.json) · [Python replay](benchmark.py).
