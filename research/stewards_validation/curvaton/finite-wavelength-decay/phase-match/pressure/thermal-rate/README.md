# Curvaton acoustic transfer with a temperature-dependent decay rate

In the constant-rate calculation, the outgoing acoustic envelope at the selected interior wave number is 28.43% above the power law through the two band endpoints. This test changes the decay law while matching final expansion and keeping the initial field, radiation, inherited mode and mass ramp fixed. It borrows the temperature-dependent damping mechanism from earlier curvaton work and uses a different smooth effective rate law. [Kitajima et al.](https://arxiv.org/abs/1407.5148)

The radiation-rest-frame derivative of the scalar enters the local field friction. The radiation energy equation receives that same lost kinetic energy. Perturbing the law yields δΓ/Γ = β δᵣ with β = ρᵣ/[4(ρ* + ρᵣ)] on the Newtonian-gauge slice. In the resolved equations this adds −Γβδᵣ times the field velocity to its perturbed acceleration and the corresponding positive energy source to radiation. In the averaged equations the new energy terms are −(Γ/H)βδᵣ in fractional cold continuity and +(Γ/H)(ρc/ρᵣ)βδᵣ in fractional radiation continuity. Their density-weighted sum is zero. The first-order spatial transfer gains no new term proportional to δΓ because the background momentum vanishes. The averaged pressure still uses the earlier free-field-based closure.

The fitted low-temperature rate is 0.628422 times the original constant rate. Holding H/m fixed, the independent background solver matches the final expansion to 1.5 × 10⁻¹⁴ e-folds. The residual curvaton energy fraction is below 4.7 × 10⁻⁷ at the comparison epoch. The long-wave curvature derivatives are 26.95919 for constant decay and 27.67714 for thermal decay. Homogeneous finite differences agree with each linear calculation, with relative discrepancies below 6 × 10⁻¹⁰.

| q | Constant E/abs(ζ₀) | Thermal E/abs(ζ₀) | Thermal increase |
|---|---:|---:|---:|
| 0.000300 | 0.00802914 | 0.00847391 | 5.539% |
| 0.00948683 | 0.000259363 | 0.000273785 | 5.560% |
| 0.030000 | 0.0000591667 | 0.0000624587 | 5.564% |

Here ζ₀ is each law's long-wave derivative, so the amplitude ratios compare at the same linear large-scale scalar normalization. The interior deviations are 0.108683 dex (constant) and 0.108694 dex (thermal). Moving to the earlier handoff with tighter integration changes the thermal interior amplitude by 0.0063%. Evolving to half the original terminal H changes it by 0.0107%, while reducing the residual curvaton fraction below 1.1 × 10⁻¹³. These numerical sensitivities are comparable to or larger than the measured difference in chord offsets. The resolved finding is that this alternative preserves the roughly 28% interior excess and changes the normalized outgoing amplitude by about 5.5%.

The original three envelopes reproduced exactly. The largest normalized finite-wavelength Hamiltonian residual in the thermal fluid integrations was 1.1 × 10⁻⁹. The comparison covers one temperature law, three selected modes and the same assumed mass ramp and pressure closure. It gives a conditional sensitivity result. A microscopic decay interaction and observable propagation remain separate scientific questions.

From the parent directory, run `python thermal-rate/measure.py` with NumPy and SciPy. [Frozen protocol](protocol.md) · [Numerical receipt](results.json)

The figure shows the three evaluated modes. Line segments guide the eye between samples. Run `python thermal-rate/figure.py` with Matplotlib. [Comparison figure](thermal-comparison.png)
