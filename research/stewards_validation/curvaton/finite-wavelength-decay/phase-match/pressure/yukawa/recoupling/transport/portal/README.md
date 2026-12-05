# A portal turnover and visible entropy can reduce dark radiation

A later turnover with 24 or 32 extra visible bosonic degrees gives $\Delta N_{\rm eff}=0.11254$ or 0.10412. Both are below the published ACT plus Planck primary-CMB upper limit of 0.114 for adiabatic, strongly self-interacting radiation. The 32-degree case is farther below the limit and changes the final curvature perturbation power by 0.49% at fixed initial power. These are effective thermal histories with conditional curvature normalization. The new species, their couplings and the portal collision integral remain to be specified. [ACT DR6 interacting-radiation bounds](https://arxiv.org/html/2503.14454v2#S6.SS5.SSS1)

![Dark radiation after the portal turns over and visible degrees disappear](portal-and-entropy.png)

## Why the turnover and entropy release both matter

Use the reciprocal current $J=C[F(T_v)-F(T_h)]$ and $F(T)=T^5/[1+(T_*/T)^4]$. When heat capacities are relativistic, the near-equilibrium mixing rate is $CF'(T)(1/c_v+1/c_h)$ and $H\propto T^2$. The mixing-to-expansion ratio grows as $1/T$ above the characteristic scale and falls as $T^3$ well below it. The sum of comoving entropies obeys
$$
\frac{d(S_v+S_h)}{dt}=a^3 J\left(\frac{1}{T_h}-\frac{1}{T_v}\right)\ge0.
$$
With constant relativistic degrees, zero curvaton source and a hotter hidden bath, passive heat exchange approaches equal temperature without crossing it. As a result a turnover by itself can terminate unwanted exchange, but it does not lower the hidden temperature below the visible temperature. Once the heavy visible species disappear the visible entropy redistribution can do that. A heavy-mediator scattering rate can exhibit $\Gamma\propto T^5$ at low temperature. The interpolation here does not compute the energy current of any specific mediator. Near its mass threshold, resonance and real mediator production can invalidate the inferred contact-rate interpolation. [Heavy mediator beyond the contact limit](https://arxiv.org/abs/2110.10711) · [Separate entropy histories in thermally decoupled sectors](https://doi.org/10.1103/np7k-2fck)

## Fitted thermal histories

| Portal scale (GeV) | Extra visible degrees | Final $\Delta N_{\rm eff}$ | Curvature power relative to reference |
| ---: | ---: | ---: | ---: |
| Massless law through the test window | 0 | 0.14725 | 1.00000 |
| $1.8\times10^9$ | 0 | 0.66225 | 1.00005 |
| $8\times10^8$ | 0 | 0.18051 | 1.00000 |
| $8\times10^8$ | 16 | 0.17540 | 1.00266 |
| $8\times10^8$ | 24 | 0.17594 | 1.00371 |
| $8\times10^8$ | 32 | 0.17786 | 1.00461 |
| $3\times10^8$ | 0 | 0.14725 | 1.00000 |
| $3\times10^8$ | 16 | 0.12232 | 1.00277 |
| $3\times10^8$ | 24 | 0.11254 | 1.00391 |
| $3\times10^8$ | 32 | 0.10412 | 1.00491 |

The massless control is an ideal comparison through the calculated window. It would require a subsequent cutoff before additional standard-model entropy changes to retain the tabulated value. All massive visible species here have mass $10^7$ GeV. In the 32-degree later-turnover case their energy density is matched across the relativistic-to-massive equation-of-state handoff on a common total-density slice. The near-equilibrium $\Gamma_{\rm mix}/H$ is about 5.07 at the handoff and $4.8\times10^{-4}$ by $T_v=10^7$ GeV. Continued heat exchange cools the initially slightly hotter hidden bath before the visible entropy release. The exact equilibrium instantaneous-cutoff estimate is 0.10381. Starting from the measured handoff temperatures and dropping further exchange altogether would give 0.11565. The sequential calculation yields 0.10412. By contrast the earlier turnover retains substantial hidden heating, erasing the advantage of the same extra visible degrees.

Each history refits the Yukawa coupling to the original expansion at the original readout density. The 32-degree later case gives $y=3.87832\times10^{-4}$ and retains the small neglected thermal-force bound (2.84% of the vacuum force over the original matching interval). Re-evaluating nearby homogeneous patches through the visible entropy release gives $\partial\zeta/\partial\sigma_{\rm plateau}=27.5784$ and $S_{hv}/\zeta=7.04\times10^{-4}$ for that direction. At fixed reference input the predicted scalar power rises by 0.49%. To match $A_s=2.0989\times10^{-9}$ with this direction alone the initial plateau rms would be $1.6612\times10^{-6}$. This is the required normalization, with the primordial covariance still an independent input. No finite-wavelength transfer or CMB likelihood was rerun for this deformation.

## Verification

The post-readout calculation evolves comoving entropies and independently evolves the two energy densities with the massive-boson pressure. It checks agreement on the common final-density slice, nonnegative net entropy production and convergence under a finer equation-of-state grid, more Bose terms and halved curvature step. The massless control uses an analytic relaxation bound, with an integrated relaxation depth bounded below by about 29,748. A targeted first-party Claude Code review on the Pro using `claude-opus-5-5` independently recovered the relaxation scalings, entropy production and no-overshoot argument. Its first estimate double-counted photon reheating in the neutrino-normalized density. The follow-up recovered 0.104 for the ideal limit, which also agrees with the separate direct arithmetic.

Run `python turnover.py > results.json` with NumPy and SciPy. `python turnover.py --case 9 --refine > refinement.json` reproduces the tighter control. `python figure.py` requires Matplotlib.
