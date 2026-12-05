# Curvaton decay with an initially restored portal symmetry

Across five tested mean-field symmetry histories, the final hidden radiation lies between $\Delta N_{\rm eff}=0.10712618$ and $0.10713056$. The range remains below the published ACT plus Planck primary-CMB limit of $0.114$ for adiabatic, strongly self-interacting radiation. Changing the time when the vector acquires its mass shifts the predicted curvature power by up to **two percentage points** at fixed initial source power. This tests an imposed thermal order parameter with screened collisions, while the scalar and gauge plasma dynamics of an actual phase transition remain open. [ACT DR6 interacting-radiation analysis](https://arxiv.org/html/2503.14454v2#S6.SS5.SSS1)

![Mediator mass through decay and curvature dependence on the transition scale](symmetry-transition.png)

## Conserving the changing mediator energy

Use $m_V^2(T_v)=m_{V,0}^2[1-(T_v/T_0)^2]_+$ with a small smooth interval around the zero. Here $T_0$ is the thermal-curvature scale. With the gauge symmetry restored, the annihilation kernel takes its massless value and the model evolves the initially assigned vector distribution collisionlessly until the decay channel opens. Elastic scattering uses the transport cross section with a static electric regulator
$$
m_{\rm scr}^2=m_V^2+\xi^2\frac{3g_v^2T_v^2+g_h^2T_h^2}{3}.
$$
The factor $\xi$ is varied between 0.5 and 2. The regulator approximates electric screening of the charged-fermion baths. It leaves out the magnetic and dynamical parts of the thermal collision kernel. The real-vector evolution retains three continuous degrees, effectively grouping the would-be longitudinal mode with the vector in the restored phase. Production by other restored-phase channels, thermal widths and radial excitations are outside this implementation. [Electric screening in a relativistic plasma](https://arxiv.org/abs/hep-ph/0202026) · [Finite-temperature Abelian Higgs matching](https://arxiv.org/abs/2602.06962)

For a homogeneous varying mass and redshifting physical momentum, $E=\sqrt{p^2+m_V^2}$. The change in mass adds the reversible term
$$
W_V=\frac{1}{2}\frac{d m_V^2}{dN}\,g_V\int\frac{d^3p}{(2\pi)^3}\frac{f_V}{E}
$$
to $d\rho_V/dN$. The visible reservoir, which sets $T_v$ and the imposed mass here, supplies $-W_V$. Because $m_V^2=m_V^2(T_v)$, this appears as a correction to its effective heat-capacity factor in the evolution equation. The curvaton, both bath energies and the mediator are audited independently against total continuity. This is a conserving reservoir prescription for this test. A thermodynamically complete model also needs the equilibrium free energy and pressure of the symmetry-breaking sector. [Temperature-dependent mass and stress-energy consistency](https://arxiv.org/abs/0907.3841)

## What changes when the mass turns on later

| $T_0$ (GeV) | Hidden / visible temperature at reference decay | $\Delta N_{\rm eff}$ | Curvature power / original |
| ---: | ---: | ---: | ---: |
| Fixed-mass control | 1.3143 | 0.10712618 | 0.972407 |
| $3\times10^8$ | 1.6608 | 0.10713056 | 0.991824 |
| $10^9$ | 1.6609 | 0.10712658 | 0.991627 |
| $3\times10^9$ | 1.4356 | 0.10712622 | 0.976188 |
| $10^{10}$ | 1.3236 | 0.10712619 | 0.973270 |
| $1.5\times10^{10}$ | 1.3189 | 0.10712618 | 0.973019 |

The restored phase lets the hidden bath run hotter when it lasts into curvaton decay. Across these cases, the subsequent interactions cool the bath sufficiently before the temperature falls to the mass of the visible entropy carriers, $10^7$ GeV. That accounts for the nearly unchanged final radiation abundance. The $10^{10}$ GeV case is representative of transitions that precede most decay. Its curvature power differs from the fixed-mass vector result by about $+0.089\%$. At $3\times10^8$ GeV the fixed-initial-power result is closer to the original no-vector normalization. Each row refits only the homogeneous expansion at the same final readout density before measuring the response on the separate final slice.

The numerical fixed-mass limit reproduces the previous radiation and curvature results. An independent finite difference of the redshifting momentum quadrature checks the mass-work derivative. Increasing the momentum resolution from 64 to 112 nodes, narrowing the smoothing interval, and refining the collision table change the representative curvature power ratio by $3.6\times10^{-7}$. The screening and initial-population controls change that ratio by less than $7\times10^{-4}$. Peak mass work is $1.1\times10^{-6}$ of the visible heat-capacity factor for this case, and reaches $7.5\times10^{-4}$ in the latest tested transition. The total continuity check agrees within $8\times10^{-8}$ in log density throughout the scan. The Gaussian-input conversion-only local coefficient ranges approximately from $-0.876$ to $-0.868$.

## A testable radial-scalar completion

At $T_0=10^{10}$ GeV the leading charge-one equilibrium curvature formula corresponds to $\lambda_\Phi=4.39\times10^{-4}$. The radial vacuum mass is then $2.81\times10^8$ GeV, below the two-real-vector threshold. For a candidate Higgs coupling $\lambda_{\Phi H}=10^{-5}$, the nominal vacuum width to Higgs components is $1.27$ GeV, near $9.85H$ at $T=m_\Phi$ in the radiation reference. The extra positive Higgs contribution to the leading thermal quadratic term is about $0.42\%$ of the scalar-plus-gauge contribution in this estimate. This identifies a possible visible decay channel and leaves its actual plasma rate and abundance to be calculated. The vacuum potential depth divided by the total radiation density at the representative crossing is $1.9\times10^{-6}$. This number is a scale diagnostic and does not account for the equilibrium radial energy and entropy or predict latent heat.

Run `python active_mediator.py --start 300 --transition 1e10 --history` for the central test. Add `--nodes 112 --refine` for the refined trajectory, `--screening 0.5` or `--screening 2` for the regulator controls, or `--empty` for the restored-population check. The fixed-mass point uses `--transition 0 --screening 0`. See [the numerical receipt](symmetry-results.json) and `symmetry_figure.py` for the figure. The run used the MacBook Pro CPU.

[Follow-up with an evolving radial population and off-shell leakage](radial-thermodynamics.md)
