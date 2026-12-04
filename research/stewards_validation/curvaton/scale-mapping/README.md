# Which sky scale does the finite-band bounce calculation describe?

At the dust endpoint of the [constrained metric calculation](../vector-source/metric-response.md) the scalar modes occupy 0.5–2 in units of inverse length L₀. For a thermal history matched to the benchmark endpoint density, with equal scale factors at the endpoint and hot radiation slice, the observed CMB pivot has **kL₀ = 1.34 × 10⁻²⁴**. Placing that pivot at kL₀ = 1 would take **54.97 net e-folds of expansion** between those slices at the same radiation density. The modes inside the simulated band can pair to produce a large-scale vector output. Their constrained shear power on that output falls as **(kL₀)³**. Both statements concern the specified dust calculation.

![CMB pivot versus net expansion to the hot radiation slice for three radiation densities](scale-map.png)

## Entropy and the endpoint ruler

Let a₀=1 today, a_f denote the end of the benchmark contracting dust interval, a_R the scale factor on a later thermal radiation slice and N=ln(a_R/a_f). N is a *net* ratio. It includes any contraction and expansion between those slices. The dust normalization gives |H_f|=2/L₀ with M L₀=10⁵ in reduced Planck units. Parameterize the hot radiation energy by ρ_R=ξ·3M²H_f². A value of ξ=1 matches the two densities by choice. No matching equation through the bounce determines either ξ or N here.

With g_ρ=g_s=106.75 on the early slice, photon temperature 2.72548 K today and g_s0=43/11 in the instantaneous-neutrino-decoupling approximation, the temperature and scale factors obey

```
T_R = [90 ξ/(π² g_ρ)]^(1/4) sqrt(M |H_f|)
a_R = (T_γ0/T_R) [g_s0/(g_s,R Δ)]^(1/3)
x_* = k_* L₀ exp(N)/a_R
```

Here k_*=0.05 Mpc⁻¹ is the angular comoving wavenumber and Δ=S₀/S_R is the increase of comoving entropy. For the [existing continuous curvaton decay](../continuous_decay.py), Δ=2.48645. This uses the simulated comoving radiation energy after decay divided by its initial value, raised to the 3/4 power. It assumes no other entropy production, thermalization into one bath and constant effective degrees of freedom during that decay, before neutrino decoupling. Later equilibrium changes in degrees of freedom enter through g_s. A different decay epoch or extra radiation component needs its own history. [Thermal cosmology, PDG §22](https://pdg.lbl.gov/2025/reviews/rpp2024-rev-bbang-cosmology.pdf) · [FIRAS temperature synthesis](https://doi.org/10.1088/0004-637X/707/2/916) · [Planck scalar pivot](https://doi.org/10.1051/0004-6361/201833910) · [CODATA natural units](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf)

| Radiation density ratio ξ | T_R (GeV) | Pivot kL₀ for N=0 | N for pivot kL₀=1 |
|---:|---:|---:|---:|
| 1 | 5.89 × 10¹⁵ | 1.34 × 10⁻²⁴ | 54.97 |
| 10⁻⁴ | 5.89 × 10¹⁴ | 1.34 × 10⁻²⁵ | 57.27 |
| 10⁻¹² | 5.89 × 10¹² | 1.34 × 10⁻²⁷ | 61.88 |

For ξ=1 and N=0 the scalar band has present comoving wavelengths equivalent to free-wave frequencies **28.8–115 MHz**, using f=ck/(2π). This conversion labels wavelengths. It predicts neither radiation in that band today nor an observable gravitational-wave amplitude. The calculation makes a red tilt of the scalar spectrum a different target from the endpoint kL₀≈1 slope discussed in the [matching check](../vector-source/pivot-matching.md). At this mapped pivot the free dust mode is deep in its scale-invariant limit.

## Can short scalar waves source a long vector mode?

Write p, q and x for dimensionless scalar and vector wavenumbers multiplied by L₀, μ for the cosine between p and the vector wavevector, and q²=p²+x²−2xpμ. At η/L₀=−1 the exact complex dust modes give

```
|J_pair|² = p²(1−μ²) (q−p)² [1+(1/p+1/q)²]/(16 p q).
```

The common growing-mode velocity cancels in the antisymmetric transverse momentum. At small x, (q−p)/x tends to −μ. The two Wick contractions and the angular integral ∫(1−μ²)μ² dμ=4/15 yield P_J/x² → ∫(p²+4)dp/(120π²). With the original momentum constraint and shear convention, the contribution to the dimensionless shear per logarithmic interval is

```
d⟨σᵢⱼσⁱʲ⟩/(H_f² d ln k) = x³ ∫[p_min,p_max] (p²+4)dp / [480 π⁴ (M L₀)⁴] × [1+O(x)] .
```

The hard edges affect a radial interval of width O(x) and give the indicated relative correction. For the specified band the coefficient is **1.8446687 × 10⁻²⁴**. A direct finite-x angular and radial integration reproduces the archived result at x=0.1 to 4.3 × 10⁻⁹ relative. At x=10⁻⁸ the numerical coefficient differs from its limit by 8.2 × 10⁻⁹. The analytic limit gives **4.47 × 10⁻⁹⁶ per log k** at the example pivot. This is the shear on the contracting slice from the retained spectator modes. The result leaves open the adiabatic and mixed stresses, other scalar wavelengths, the renormalization prescription and the through-bounce transfer. Extending the ultraviolet edge raises the coefficient, including a term cubic in the cutoff. A restriction on the total shear requires additional physics.

[Executable calculation](scale_mapping.py) · [Exact outputs, density scenarios and refinement checks](scale-mapping.json) · [Plot source](plot_scale_map.py). Run `python3 scale_mapping.py` from this directory to print the receipt. A first-party OAuth Claude Code Sonnet 5.5 review on Pro independently recovered the same analytic coefficient from the dust mode and kernel definitions. All numerical integrations and the thermal mapping were run on Pro by Codex.
