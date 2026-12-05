# A massive vector produces a much stronger thermal resonance

A finite-width massive-vector calculation retains a low dark-radiation density for three tested masses. With the same 32 additional visible bosonic degrees as the smooth-portal benchmark, a $3\times10^8$ GeV vector gives $\Delta N_{\rm eff}=0.10713$ and changes the curvature power by −2.70% at fixed input. The $10^8$ GeV case gives 0.12526, above the ACT plus Planck primary-CMB limit of 0.114 and below the 0.134 limit from the combination including lensing and BAO. The comparison assumes adiabatic, strongly self-interacting radiation with no dark-matter coupling. The results apply to this effective broken-phase particle content, collision kernel and fitted expansion. [ACT DR6 radiation analysis](https://arxiv.org/html/2503.14454v2#S6.SS5.SSS1)

![Massive-vector heat transfer and the resulting hidden radiation density](massive-vector.png)

## Collision model

Take a massive $U(1)_{L_\mu-L_\tau}$ vector coupled to the existing massless hidden Dirac fermion. In the high-temperature visible plasma the two charged leptons and two Weyl neutrinos give three Dirac-equivalent channels. A vectorlike hidden charge adds no gauge anomaly. The width is split equally between the two baths. Matching the high-temperature *annihilation* coefficient to the smooth model gives $g_v=0.03160$, $g_h=0.05472$, and $\Gamma_V/M_V=1.589\times10^{-4}$. Elastic exchange is included separately and changes the high-temperature total exchange rate. The normalization is a matching assumption and was not fitted to a laboratory limit. [Gauged lepton-family difference](https://doi.org/10.1103/PhysRevD.43.R22)

For one massless Dirac initial and final channel the spin-averaged annihilation cross section is
$$
\sigma(s)=\frac{g_v^2g_h^2}{12\pi}
   \frac{s}{(s-M_V^2)^2+M_V^2\Gamma_V^2}.
$$
A one-way Maxwell–Boltzmann energy source has integrand $s^2\sigma(s)K_2(\sqrt{s}/T)$ with prefactor $g_1g_2T/(32\pi^4)$. Subtract the sources evaluated at the two bath temperatures for the net current. The finite-width integral agrees with the inverse-decay energy transfer in the narrow-width limit at $M_V/T=3$ to 0.006%. The asymptotic annihilation energy source scales as $T^5$ above the pole and as $T^9/M_V^4$ below it. The narrow pole dominates the rate between those limits. [Early-universe collision and transfer integrals](https://arxiv.org/abs/2001.04466) · [Heavy mediator resonances and the limits of contact operators](https://arxiv.org/abs/2110.10711)

Elastic scattering uses the incoming center-of-mass transport weight $1-\cos\theta_*$, with both charge signs. Averaging the outgoing momentum at fixed incoming momenta gives a bath-to-bath energy transfer of $(1-\cos\theta_*)(E_v-E_h)/2$. For Maxwell distributions the invariant rate with different bath temperatures depends on their geometric mean $T_g=\sqrt{T_vT_h}$. Differentiating with respect to the two inverse temperatures gives the net elastic source $(T_v-T_h)F_{\rm tr}(T_g)/(4T_g)$, where $F_{\rm tr}$ is the energy-weighted collision density for the transport cross section. Integrating over the two incoming energies and their relative angle independently agrees with the one-dimensional reduction to about four parts per million at a test point away from equal temperature.

## Thermal histories

| Vector mass (GeV) | Mixing rate / H at readout | Mixing rate / H at $10^7$ GeV | $\Delta N_{\rm eff}$ | Curvature power relative to original |
| ---: | ---: | ---: | ---: | ---: |
| $10^8$ | 701 | $1.35\times10^5$ | 0.12526 | 0.98655 |
| $3\times10^8$ | 5,757 | 0.2923 | 0.10713 | 0.97304 |
| $10^9$ | 34,362 | 0.001817 | 0.10409 | 0.94092 |
| $3\times10^9$ | 9,252 | $2.22\times10^{-5}$ | 0.10383 | 0.92959 |

The smooth model had a mixing-to-expansion ratio of about 5 at readout. The resonance substantially strengthens the actual collision current and lowers the hidden overtemperature at decay. The lightest vector keeps the baths coupled through more of the visible entropy release. The other masses separate earlier and yield lower dark-radiation densities. The $3\times10^8$ GeV case has fitted curvature gradient corresponding to a conditional initial plateau rms of $1.6882\times10^{-6}$ to supply the reference $A_s$. This requires an independent primordial normalization. The pre-readout integration carries the pole in a quasi-stationary current without propagating mediator stress-energy. Its estimated share of bath energy near reference decay is 3.52% for this mass, so the percent-level curvature changes have a model-systematics limitation.

## Real mediator after readout

The storage check solves for the occupation at each redshifting momentum,
$$
(\partial_t-Hp\partial_p)f_V
 = \frac{M_V}{E_V}\big[\Gamma_v(f_v^{\rm eq}-f_V)+\Gamma_h(f_h^{\rm eq}-f_V)\big],
$$
subtracting the matching pole window from the two-body term so real inverse decays are counted once. The vector contributes energy and pressure to expansion. This check gives $\Delta N_{\rm eff}=0.1071262$ at $3\times10^8$ GeV and 0.1040892 at $10^9$ GeV. For the first mass, doubling the momentum resolution and widening the removed pole window changes the final radiation by about $10^{-8}$; starting the mediator empty on the same density slice changes it by about $10^{-8}$. The independent energy audit agrees within $3\times10^{-8}$ in log density. This establishes insensitivity to mediator storage **after** readout for these points. Resolving the mediator population through curvaton decay is still needed to make the curvature changes quantitative.

The additional visible degrees, their visible decay channels, the vector symmetry-breaking history, thermal screening and quantum statistics, and possible mixing into a massless gauge interaction remain open. The calculation does not apply the ACT likelihood directly.

`vector_portal.py --mass 3e8` produces the fitted history. `--samples 801` refines the collision table. `mediator_storage.py` accepts a saved per-mass output to evolve the mediator distribution. `results.json` contains four mass histories and both phase-space controls, and `figure.py` renders the comparison. Calculations were run on the Pro with Python, NumPy and SciPy. No cloud compute was used.

[Follow-up with the real mediator during active curvaton decay](active-mediator.md)
