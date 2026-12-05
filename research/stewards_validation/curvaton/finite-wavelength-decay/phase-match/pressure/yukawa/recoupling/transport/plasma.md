# High-temperature Standard Model shear in the curvaton calculation

The visible bath runs from 2.52 × 10¹⁰ to 3.84 × 10⁸ GeV over the active-decay calculation. For this range we use the published right-handed-lepton estimate η/T³ = 16/[g_Y⁴ ln(5T/m_DY)] with m_DY/T = √(11/6)g_Y, and the one-loop running of unbroken-phase g_Y. The matching value is g_Y(M_t) = 0.35830. The estimate gives η/s = 5.69–6.31 with gρ = g_s = 106.75. This is a literature-based approximation that omits a full multi-species Standard Model collision calculation. [Hypercharge shear estimate, eq. 4.1](https://arxiv.org/abs/1504.02569) · [Electroweak matching and running](https://arxiv.org/abs/1307.3536)

Even attributing the viscosity entirely to the smaller right-handed-lepton enthalpy and using the proxy τ = 5η/w_R, the maximum of τ max(k/a,H) is 0.0417 at the upper endpoint on this history. The wavelength is therefore long relative to this estimated microscopic time. Cumulative damping can still be large. The isolated visible sound exponent from H/Γ_ref = 100 to 0.02 scales from 0.00158 at the low sample to 1.58 at the interior sample and 15.83 at the high sample. These exponents diagnose the expected scale dependence before solving the coupled response. They do not account for continuing acoustic excitation through the other fluid.

We keep the fitted background and decay and portal terms fixed. Changing the hidden gauge coupling from 0.25 to 0.40 gives next-to-leading-log hidden η/s from 5,636 to 991. Using only the hard on-shell estimate at H=Γ_ref, the dominant-mode pair threshold is about 0.17–0.28 of the vacuum scalar mass. This changes the illustrative hard-pole phase-space prefactor from 0.985 to 0.961 at that epoch. Earlier-time dispersive changes, off-shell energy transfer and the full screened collision kernel are still missing. The hidden-rate sensitivity varies only relaxation at fixed background. [Hidden shear coefficients](https://arxiv.org/abs/hep-ph/0302165) · [Thermal fermion decay, eq. 63 and following](https://arxiv.org/abs/1305.0267)

## Thermal fluctuation diagnostic

A dissipative deterministic transfer can become very small. As a separate late-time scale check, compare the coherent visible amplitude with fluctuations in an isolated, locally thermalized visible fluid. The canonical energy variance density is T² dρ/dT. With X ≈ δρ/(4ρ) on these short wavelengths and ρ ∝ gρ T⁴, its dimensionless equilibrium power is 15(k_phys/T)³/(4π⁴gρ). Starting with zero stochastic power at H/Γ_ref = 0.1, evolve the oscillation-averaged variance toward this local equilibrium value at twice the amplitude damping rate. This assumes local white thermal noise, phase averaging and isolation of the visible bath. It does not solve the correlated stochastic exchange between the two fluids.

For comparison only, extrapolate a flat initial scalar amplitude from the reference CMB normalization, divide by the separately evaluated long-wave transfer of the refitted 5.5-degree background, and convert the visible acoustic norm to density rms with the phase-average factor 1/√2. This gives a diagnostic of whether deterministic damping alone can support an observable claim.

## Coupled result

| q | Coherent total norm retained vs ideal | Coherent visible density rms in X | Isolated late thermal estimate in X |
|---:|---:|---:|---:|
| 0.000300 | 98.28% | 2.48 × 10⁻⁷ | 1.94 × 10⁻¹³ |
| 0.00948683 | 15.44% | 1.32 × 10⁻⁹ | 7.93 × 10⁻¹⁰ |
| 0.030000 | 1.00 × 10⁻⁵% | 1.95 × 10⁻¹⁶ | 5.08 × 10⁻⁹ |

The shortest-wavelength coherent norm falls by seven orders of magnitude. The isolated stochastic estimate there is about 2.61 × 10⁷ times the extrapolated deterministic rms. It is about 0.60 times that rms at the middle sample. These are conditional scenario comparisons, with an assumed flat initial input over a large extrapolation in scale. Changing the hidden relaxation in the bracket changes the middle total coherent norm by −0.25% to +0.87% while the residual hidden norm changes much more. The reference CMB normalization is used only for this diagnostic.

An endpoint-chord excess inflates when the shortest-wavelength endpoint has effectively vanished. The large number recorded in the raw result tracks that loss of the denominator. The attenuation and coherent-to-thermal ratios are the relevant outputs in this regime. The nominal 28% ideal-fluid excess cannot serve as a quantitative prediction for this Standard Model shear estimate. The modeled spectrum also lacks coupled stochastic sources and the physical projection to current observables.

Increasing the shortest-mode hierarchy from 18 to 32 and tightening the solver changes its already-small total norm by 0.068% relatively. The maximum normalized Einstein constraint residual is below 2 × 10⁻⁹ in the central runs. A separate Green-function quadrature matches the isolated noise variance integration. The original low-mode transport benchmark reproduced byte for byte after making the shear input temperature-dependent.

To reproduce, run `python transport/plasma.py --index I` for I = 0, 1 and 2, place the outputs in one directory as `0.json`, `1.json` and `2.json`, and run `python transport/plasma.py --assemble DIRECTORY`. The plotted lines connect the three measured samples. [Numerical receipt](plasma-results.json) · [Damping and noise figure](plasma-transport.png) · [Equilibrium fluctuation relation](https://arxiv.org/abs/1302.6463)
