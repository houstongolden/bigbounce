# Sound damping from the post-decay bath to 1 TeV

For one neutral conformal fluid, the longitudinal sound pole has ω=±k_phys/√3−i(4η/3)k_phys²/[2(ρ+P)] to leading viscous order. With ρ+P=sT, the positive amplitude optical depth is I=(2/3)(η/s)∫dt k_phys²/T. Power attenuates as exp(−2I). See [Kovtun, hydrodynamic fluctuations, Sec. 2](https://arxiv.org/abs/1205.5040). Assume local equilibrium, flat radiation expansion, constant η/s, no bulk viscosity and constant g*=g_s=106.75 through 1 TeV.

Entropy conservation gives u=k_phys/T=constant. Using H=B T² with B=√(π²g*/90)/M_reduced and dt=−dT/(HT), I=(2/3)(η/s)u²(1/T_end−1/T_start)/B. Frequencies label present wavelengths, and 2π converts Hz to angular frequency; the independently computed bounce ruler agrees. Run `python attenuation.py`; its log-proper-time quadrature reproduces the temperature integral to roundoff.

The shared starting temperature is 8.72339×10⁷ GeV at resolved N=14. The radiation-dominated H/Γ=0.02 measurements occurred earlier at 3.88779×10⁸ GeV (resolved) and 1.58543×10⁸ GeV (fitted dust). Propagate each phase-insensitive envelope to the common start. At the lower edge and illustrative η/s=1/(4π), the additional amplitude depths are 0.00005641 and 0.00003271 respectively. During this interval the modes are inside the sound horizon and the measured residual matter fraction is below 10⁻⁹.

| wavelength label | I/(η/s) to 1 TeV | η/s for one e-fold | η/s for half amplitude | log₁₀ amplitude fraction at 1/(4π) |
|---|---:|---:|---:|---:|
| 7.730 kHz | 79.7213 | 0.012544 | 0.008695 | −2.75517 |
| 773.0 kHz | 797213 | 1.2544×10⁻⁶ | 8.6946×10⁻⁷ | −27551.7 |

At the lower edge a common fluid multiplies both amplitudes by 0.001757 from the shared start. The fitted-dust/resolved ratio 0.42091 changes only by exp(0.00002370) during the unequal pre-start intervals. Thus a differential transfer can persist while the two absolute perturbations damp strongly. At the upper edge the large log attenuation is the formal dissipative transfer of this deterministic linear mode; a thermal fluctuation floor would require a stochastic model.

Across the two edges u=4.10×10⁻⁷–4.10×10⁻⁵. At the common start ω_sound/H=1931–193078 and grows during cooling. For the illustrative viscosity the damping rate divided by sound frequency is 3.77×10⁻⁸–3.77×10⁻⁶. These tests establish scale separation within the constitutive model. Its microscopic applicability additionally requires collision/relaxation times short relative to the acoustic period. Neither the Standard Model viscosity, species-dependent transport, decoupling nor an observable today follows from this example.

### Published shear estimate applied over 2 TeV to 1 TeV only

Ghiglieri & Laine estimate η/T³≈400 at hypercharge coupling g₁≈0.36 in Eq. 4.2 and vary η/T³ from 100 to 400 for Fig. 2. Their observable is thermally emitted gravitational-wave energy. Here only their shear-viscosity coefficient enters scalar sound attenuation. They caution that running couplings above the electroweak crossover require additional species and reaction channels, and suggest the viscosity may decrease. Their plotted variation serves as an indicative sensitivity range; it supplies no measured TeV confidence interval. [Ghiglieri & Laine, Sec. 4 and Fig. 2](https://arxiv.org/pdf/1504.02569)

For the lower edge and constant g=106.75, s/T³=2π²g/45. In the single neutral fluid the octave contributes I=39.8611 η/s. Taking η/T³=100 or 400 gives I=85.13 or 340.51, respectively, hence log₁₀(A_out/A_in)=−36.97 or −147.88. A single amplitude e-fold requires η/T³=1.175 and half amplitude requires 0.814. The dissipative gradient k_phys η/(sT) ranges from 8.75×10⁻⁷ to 3.50×10⁻⁶. Small local gradients can thus accumulate appreciable damping over cosmological times. Microscopic relaxation and coupled Standard Model species remain untested. Run `python tev_octave.py` to reproduce the numbers.
