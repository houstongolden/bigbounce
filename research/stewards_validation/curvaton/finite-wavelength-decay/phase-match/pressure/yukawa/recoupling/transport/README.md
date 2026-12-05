# Transport requirements for the acoustic band

The prior calculation treated the two baths as perfect radiation fluids. To test this approximation, we refit the same effective recoupling background after adding two dark gauge-boson degrees of freedom to the fermion bath. That gives a massless U(1) bath with one Dirac fermion and gρ = 5.5. The refit preserves the reference final expansion and gives y = 0.000386918, a maximum sampled thermal-force bound of 3.22%, and a final hidden energy fraction of 4.98%. The on-shell width used in that background still omits the thermal gauge dispersion and scattering corrections. It is a background for a transport consistency check, without a fully matched microscopic decay history.

## The rates test different approximations

For a neutral conformal bath, Dη = η/(ρ+P) = (η/s)/T is the shear diffusion coefficient. We compare max(k/a,H) Dη with a chosen diagnostic limit of 0.1. The actual sound frequency is k/(√3a). For the hidden example, use the published next-to-leading-log U(1) result η/T³ = 188.38/[e⁴ ln(5.007√3/e)], with one-species Debye mass eT/√3. The entropy density is 2π²gρT³/45 in this idealized bath. At e = 0.303, this gives η/s ≈ 2,762, versus 7,758 at leading logarithmic order. These are perturbative estimates at fixed coupling. Gauge thermal masses and the full collision operator would be needed for the decay itself. [Gauge-theory transport formula and Table I](https://arxiv.org/pdf/hep-ph/0302165)

The derivative of the phenomenological bath exchange with respect to a redistribution of energy at fixed total bath energy is −5(Jᵥ/ρᵥ+J𝒇/ρ𝒇)/4, where Jᵢ is proportional to Tᵢ⁵. Its absolute value gives a local heat-relaxation scale for the specified exchange. At H = Γ_ref this rate is 2.40 × 10⁻², 7.60 × 10⁻⁴ and 2.40 × 10⁻⁴ times the acoustic frequency at the three respective wave numbers. It can equilibrate the homogeneous baths over cosmic time even while it is slow compared with acoustic oscillations. Internal shear relaxation and inter-bath heat transfer probe different physics.

## Local fluid validity and cumulative losses

For an isolated conformal sound mode with weak local gradients, the first-order attenuation exponent accumulated over the late interval is (2/3) ∫ Dη (k/a)² dt. We use H/Γ_ref from 0.1 to 0.02, after the remaining condensate fraction first falls to 1.75 × 10⁻⁴. Quadrature and an independent Simpson calculation agree. The following ceilings apply to this refit. The hidden local column also covers the earlier interval back to H/Γ_ref = 10. [Sound dispersion](https://arxiv.org/abs/0806.0788)

| q | Hidden η/s ceiling for the local fluid gate | Hidden η/s ceiling for less than 10% isolated late loss | Visible η/s ceiling for less than 10% isolated late loss |
|---:|---:|---:|---:|
| 0.000300 | 136,800 | 976 | 914 |
| 0.00948683 | 4,326 | 0.976 | 0.914 |
| 0.030000 | 1,368 | 0.0976 | 0.0914 |

At e = 0.303 the peak hidden transport ratios over the tested interval are 0.00202, 0.0638 and 0.202. The low and middle modes pass the chosen local criterion. Their isolated late attenuation exponents are 0.298 and about 298, respectively. We omit a hidden attenuation exponent for the upper mode at this coupling because the gradient criterion fails. At the larger illustrative coupling e = 0.5 the upper mode passes, but the next-to-leading-log estimate still gives an isolated late exponent of about 473. The exact numbers should not be extrapolated to strong coupling.

These exponents are a diagnostic for an isolated bath. They do not give the surviving total or visible acoustic norm in the coupled problem. The visible transport is unspecified, and effectively multiplying the perfect-fluid envelope by a hidden damping factor would ignore energy and momentum exchange and the visible component. A dissipative coupled calculation is needed where the hydrodynamic criterion holds. A kinetic treatment is needed where it fails.

Run `python transport/check.py` from the parent directory with NumPy and SciPy. The receipt includes the original fermion-only background, the U(1) refit, epoch values for each mode and a coupling scan. Run `python transport/figure.py` with Matplotlib for the comparison. [Frozen protocol](protocol.md) · [Numerical receipt](results.json) · [Viscosity figure](viscosity-budgets.png)
