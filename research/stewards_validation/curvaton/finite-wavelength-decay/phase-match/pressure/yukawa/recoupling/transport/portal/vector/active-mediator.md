# The real mediator through curvaton decay

At fixed vector mass $3\times10^8$ GeV the phase-space evolution through decay gives $\Delta N_{\rm eff}=0.10712618$. Adding real-mediator energy and pressure throughout the modeled decay changes the curvature power by **−0.065%** relative to the preceding vector collision model. The larger change relative to the original two-bath benchmark remains **−2.76%** at fixed initial curvature-source power. The radiation abundance is below the published 0.114 ACT plus Planck primary-CMB bound for adiabatic, strongly self-interacting radiation under that likelihood's assumptions. [Earlier vector model](README.md) · [ACT DR6 interacting radiation](https://arxiv.org/html/2503.14454v2#S6.SS5.SSS1)

![Curvaton and mediator during the common-density decay calculation](active-mediator.png)

## Fixed-density tests

The resolved oscillator and its pressureless averaged continuation supply the curvaton density and bath temperature ratio at a common Hubble rate. The total density is held constant across the handoff, including the initialized mediator. During decay the curvaton loses $\Gamma_\sigma\rho_\sigma$ to the hidden bath with the original angular-averaged, threshold- and Pauli-suppressed width. The radiation exchanges energy both through off-shell collisions and through decay and inverse decay of the real vector. The vector's momentum-resolved stress-energy is included in Friedmann expansion and in an independent total-energy continuity check. At $H/\Gamma_{\rm ref}=0.02$ the original expansion is matched by refitting the Yukawa coupling, yielding $y=3.40182\times10^{-4}$ for the reference row.

| Handoff $H/\Gamma_{\rm ref}$ | Initial real-vector distribution | Comoving curvaton already lost | $\Delta N_{\rm eff}$ | Curvature power / original |
| ---: | --- | ---: | ---: | ---: |
| 100 | Stationary | 0.0587% | 0.10712618 | 0.972385 |
| 300 | Stationary | 0.0116% | 0.10712618 | 0.972407 |
| 1000 | Stationary | 0.00174% | 0.10712618 | 0.972427 |
| 300 | Empty | 0.0115% | 0.10712619 | 0.972577 |
| 300 | Stationary, refined | 0.0116% | 0.10712619 | 0.972409 |

The vector reaches about 1.87% of the energy density when sampled during the trajectory. The total-density continuity audit closes within $6.1\times10^{-9}$ in log density across the listed runs. A negligible signed integration residual in the final vector energy fraction is below $10^{-19}$ in magnitude. The result is stable to the tested handoffs and initial mediator populations. The test uses a fixed broken gauge phase and the same energy source before the handoff in all cases.

For a single Gaussian initial curvaton direction, five-point finite differences on the final common-density slice give $N_\sigma=27.1288$, $S_{hv}/\zeta=-2.35\times10^{-5}$, and a local conversion contribution $f_{\rm NL}=(5/6)N_{\sigma\sigma}/N_\sigma^2\simeq-0.871$. The values across the controls range from −0.8717 to −0.8709. This contribution is within the published Planck temperature and polarization measurement $-0.9\pm5.1$. The comparison assumes Gaussian input and leaves intrinsic non-Gaussianity from contraction or the bounce unconstrained. Matching $A_s$ with only that direction would require an initial rms near $1.689\times10^{-6}$ per logarithmic wavenumber. [Non-instantaneous curvaton conversion](https://doi.org/10.1103/PhysRevD.74.103003) · [Planck local-bispectrum measurement](https://doi.org/10.1051/0004-6361/201935891)

## Candidate visible particles and the remaining thermal gate

Take 32 real SM-singlet scalars with distinct masses from $8\times10^6$ to $1.2\times10^7$ GeV, a quartic $\lambda S_i^2H^\dagger H/2$ with $\lambda=0.1$, and a trilinear $\kappa_iS_iH^\dagger H$ with $\kappa_i=10^3$ GeV. In the massless Maxwell–Boltzmann limit the four real Higgs components give $\Gamma_{\rm chem}=\lambda^2T/(32\pi^3)$ per singlet for small chemical imbalance. The radiation-reference rate is about $62H$ at $10^{11}$ GeV. The nominal vacuum width into four Higgs degrees is $\kappa_i^2/(8\pi m_i)$, about $14$–$48H$ at the species' respective masses using the radiation-reference expansion. The mass spacing is vastly larger than the widths so this model does not rely on keeping all but one exactly degenerate linear combination stable. Actual abundances and decay rates require finite-temperature Higgs kinematics and a kinetic calculation. Replacing the degenerate Bose equation of state with this mass spread gives $\Delta N_{\rm eff}=0.10714548$ in the thermal-equilibrium calculation. [Scalar singlets and the Higgs portal](https://arxiv.org/abs/1608.06619)

For a minimal charge-one equilibrium breaking scalar, the Pro benchmark's coupling implies a vacuum expectation value of $9.50\times10^9$ GeV. The positive self-interaction term in the leading thermal mass already gives a curvature-change temperature no higher than $\sqrt{3}$ times that value, about $1.64\times10^{10}$ GeV. This is a bound on the zero of the leading-order quadratic term under thermal equilibrium, rather than a prediction of transition or nucleation temperature. The tested visible temperatures at the fixed-density handoffs are approximately $2.34$, $4.21$ and $7.88$ times $10^{10}$ GeV. Even the latest handoff lies above this leading scale. A thermally populated minimal breaking sector therefore needs an explicit symmetric-phase and transition calculation before the fixed vacuum mass can be used over the entire history. A nonequilibrium breaking sector is a separate possibility. [Finite-temperature Abelian Higgs matching](https://arxiv.org/abs/2602.06962)

A first-party Claude Code check on the Pro using `claude-opus-5-5` independently reproduced the thermal-curvature coefficient, the singlet chemical-relaxation rate, and the four-channel vacuum width. This checked the rates and scale, while the dynamics and convergence checks were run with the local Python solver.

The main numerical receipt is [active-mediator-results.json](active-mediator-results.json). Run the calculation with `python active_mediator.py --start 300`, refine with `--nodes 112 --refine`, or use `--split-visible-masses --background-only` for the mass spectrum check. The compact central trajectory uses `--history`. The run used CPU on the MacBook Pro.

[Follow-up with a temperature-dependent vector mass and static screening](symmetry-transition.md)
