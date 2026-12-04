# A transverse-source check before calculating cosmological backreaction

For a minimally coupled canonical spectator on an unperturbed spatially flat FLRW background, the anisotropic spatial stress contains a term proportional to ∂ᵢσ ∂ⱼσ / a². Pure traces and gradients vanish under transverse projection of its divergence. We test only this gradient term at a fixed scale factor, setting a=1. For σ(x)=cos(p·x)+cos(q·x) and k=p+q, its positive Fourier coefficient after the transverse projection is −i (|q|²−|p|²) P(k)p / 4, where Pᵢⱼ=δᵢⱼ−kᵢkⱼ/|k|². The factor 1/4 includes both real-cosine coefficients and both orderings. Equal-length modes cancel, while two non-collinear modes of different lengths can source the transverse channel.

We formed the real-space stress on a 32³ periodic grid, Fourier-projected the tensor at k and took its divergence. The two regression cases agree with the analytic vector to 10⁻¹³ absolute tolerance. Run `python check.py` with NumPy. This isolated stress term has dimensionless test units. The metric constraints, other fields, temporal correlations, gauge-invariant evolution and CMB normalization remain to be calculated. A nonzero source in this toy does not establish physical backreaction or invalidate a bounce model.

## Equal-time Gaussian spectator benchmark

Take a real, homogeneous, isotropic, mean-zero, Gaussian canonical spectator. Define σ(x)=∫d³p σ(p)exp(ip·x)/(2π)³ and ⟨σ(p)σ(p′)*⟩=(2π)³δ³(p−p′)Pσ(p). Use Pσ(p)=(2π)^(3/2)Σ²L³ exp(−p²L²/2). Its real-space variance is Σ² and its correlation at separation d is Σ²exp(−d²/2L²). L is comoving. The numerical fixture uses L=3 comoving Mpc, Σ=0.02 reduced Planck masses and scale factor a=0.7. These are illustrative units and amplitudes; no cosmological abundance or normalization is fitted.

Let Sᵢ be the **comoving divergence** of the angularly projected mixed spatial stress at a fixed a, i.e. Sᵢ=Pᵢⱼ(k)ikₗ[∂ⱼσ ∂ₗσ/a²](k), Pᵢⱼ=δᵢⱼ−kᵢkⱼ/k². A physical divergence would add one factor of 1/a. The pure-trace part drops out. Define P_S by summing ⟨Sᵢ(k) Sᵢ(k′)*⟩ over all three components and removing the momentum delta as above. This counts both transverse polarizations; the per-polarization answer is half the trace.

For q=k−p the symmetrized kernel is −i(q²−p²)Pp/(2a²). The two connected Wick contractions give the trace integrand (q²−p²)²|Pp|²Pσ(p)Pσ(q)/(2a⁴), integrated with d³p/(2π)³. With ℓ=p−k/2, the difference becomes −2kℓ_parallel and the Gaussian product gives exp(−L²ℓ²−k²L²/4). The Gaussian moment ∫d³ℓ exp(−L²ℓ²)ℓ_parallel²ℓ_perp²=π^(3/2)/(2L⁷) then yields

```text
P_S(k) = π^(3/2) Σ⁴ k² exp(−k²L²/4) / (a⁴ L)
⟨Sᵢ Sᵢ⟩ = ∫ dln k k³P_S(k)/(2π²) = 6 Σ⁴/(a⁴ L⁶).
```

The power units are field⁴/comoving length³. The power peaks at kL=2, and the contribution to integrated variance per log interval peaks at kL=√10. At small k the per-log variance falls as k⁵. Thus the variance in this fixture is dominated by wavelengths of order the imposed correlation scale; extending the Gaussian law to a scale-invariant cosmological spectrum would change the integral and its cutoff sensitivity.

Run `python gaussian_benchmark.py` with NumPy. It evaluates the original Cartesian tensor contraction in (|p|,cosθ) by Gauss–Legendre quadrature, independent of the shifted Gaussian derivation. It checks two quadrature orders and tail cutoffs over kL=0.05…8, zero divergence at k=0, and amplitude, scale-factor and correlation-length rescalings. The largest refined relative difference was 6.2×10⁻¹⁵. The equal-time Gaussian benchmark would fail for a missed Wick contraction, polarization factor, or inconsistent derivative convention.

### Separate single-field literature check

Zhu & Chen's Eq. 7 is the dust-contraction canonical scalar mode equation. With x=−c_s kτ and u=√(2c_s k)v, direct RK4 integration from x=200 with asymptotic vacuum data to x=0.01 gives the endpoint dimensionless curvature power divided by its superhorizon limit as 1.00008697. Eq. 8 predicts 1+x²=1.00010000. The leading dimensionless power at a(τ₀)=1 is 1/(12π²c_s τ₀²) in their Planck units. As a separate arithmetic check, their fitted coefficient C≈0.031 gives δ_V=0.85444 at A_s=2.1×10⁻⁹, g=10⁴, c_s=0.002 and ρ_V/ρ_ζ=0.001885 at c_s=1. This uses their coefficient rather than independently evaluating the vector time integrals. [Zhu & Chen, Eqs. 7–9, 147 and 150](https://arxiv.org/html/2409.09458v3)

The spectator stress above and the single-field cosmological power are distinct observables. The benchmark contains no metric or momentum constraints, temporal Green function, mixed adiabatic–entropy sources, or physical shear/backreaction. Establishing a competing or dominant cosmological source requires all those terms on a specified background and observer slice plus regulator and initial-state checks.
