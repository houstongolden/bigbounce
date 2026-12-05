# How much radiation energy can one acoustic scale deposit?

Use the comoving wavelength labeled by 7.730 kHz today, at each model's own entropy ruler. All entries below are fractional mechanical energy per **unit d ln k**, evaluated at that one k. A total heat budget requires a spectrum over a specified band.

For linear sound in a locally equilibrated neutral fluid take enthalpy w=ρ+P. The acoustic energy at fixed total entropy is w v²/2 + c_s² δρ²/(2w). The same normalization follows by expanding the local energy T⁰⁰−T_background s⁰ about equilibrium: the kinetic term is w v²/2 and dT/ds=c_s² T/s supplies the compressional term. The continuity and Euler equations conserve the spatial integral for free sound. For conformal radiation w=4ρ/3, c_s²=1/3, the fraction becomes (2/3)v²+δr²/8. At this subhorizon post-decay endpoint X=δr/4−Φ≈δr/4 and the longitudinal velocity magnitude is √3|Y|. The resolved lower-edge peak |Φ|/E over a cycle is 1.1×10⁻⁵; the mechanical-energy estimate uses the free-sound limit. The hydrodynamic equations and shear attenuation used here follow [Kovtun](https://arxiv.org/abs/1205.5040).

Use the dimensionless spectrum defined by ⟨s(k)s*(k′)⟩=(2π)³δ³(k−k′)(2π²/k³)P_s for s=δσ_plateau/M. Its canonical dust-vacuum normalization is sqrt(P_s)=1/(6Mt_B)=1.6993752×10⁻⁶ using the matched long-wave scalar amplitude; finite-k evolution is already in the complex response. Therefore d(ρ_ac/ρ)/d ln k=2P_s(|X|²+|Y|²), for transfer quadratures per unit s. No further factor for the negative Fourier mode or the temporal cycle average enters. The independent real plane control uses sqrt(2) Re(X exp(ikx)) for rms-normalized density quadrature and −i times the corresponding velocity coefficient. With nonaligned complex phases 128 spatial points and 128 acoustic phases reproduce energy 2.458 at each time.

| model | wave energy / ρ per d ln k | deposited / ρ by 1 TeV per d ln k |
|---|---:|---:|
| resolved field | 2.70621×10⁻¹³ | 2.70620×10⁻¹³ |
| dust, rate fitted at long wavelength | 4.79443×10⁻¹⁴ | 4.79442×10⁻¹⁴ |

Heating here is loss of coherent mechanical energy at fixed redshift-scaled radiation density. The illustrative constant η/s=1/(4π) calculation starts at each model's H/Γ=0.02 endpoint and multiplies energy by exp(−2I), twice the amplitude exponent. The dust model carries 17.72% of the resolved model's acoustic energy on this scale. Heating before the measured endpoints is outside this accounting. The independent transport sensitivity confined to 2–1 TeV applies to energy still present at 2 TeV.

With the specified entropy ruler, 1 TeV corresponds to 1+z≈1.28×10¹⁶. Under standard subsequent thermal equilibrium and photon production, deposition this early thermalizes into the bath; the CMB blackbody photosphere erases primordial spectral distortions above z≈2×10⁶. The photon-era blackbody visibility fit is not extrapolated numerically to the electroweak plasma. Later damping of photon temperature perturbations requires photon kinetics and an explicit distortion visibility; its heat-to-distortion partition does not apply to this neutral-fluid mechanical energy. No tensor source or detector response is calculated. [Khatri & Sunyaev, thermalization](https://arxiv.org/abs/1203.2601) · [Chluba, Khatri & Sunyaev, acoustic dissipation and distortion](https://arxiv.org/abs/1202.0057)

Run `python heat.py` with NumPy to reproduce the pair-normalization check and results.
