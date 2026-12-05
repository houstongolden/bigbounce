# Radial scalar production and entropy in the massive-vector portal

The benchmark retains $\Delta N_{\rm eff}=0.10712618$ when the symmetry-breaking radial scalar is evolved explicitly. That is below the published ACT plus Planck primary-CMB limit of $0.114$ for the assumed strongly self-interacting fluid. Starting with an empty scalar population, changing the Higgs thermal threshold, and multiplying the modeled hidden energy leakage by 100 all move $\Delta N_{\rm eff}$ by less than $10^{-8}$ in this calculation. These are controls on the Higgs channel and factorized double-virtual-vector channel of the tested model. [ACT DR6 interacting-radiation analysis](https://arxiv.org/html/2503.14454v2#S6.SS5.SSS1)

![Radial and vector abundance during cooling, together with the opening of the two-Higgs channel](radial-thermodynamics.png)

## What the scalar does

At the representative thermal-curvature scale $T_0=10^{10}$ GeV the charge-one model gives a radial vacuum mass of $2.8141\times10^8$ GeV. Its effective mass follows the leading curvature about the prescribed minimum below the crossing and the symmetric-phase origin above it. The radial and the three effective vector degrees are evolved on the same grid in redshifting momenta, with work due to both changing masses debited to the visible reservoir. For the Higgs portal $\lambda_{\Phi H}=10^{-5}$, the vacuum two-Higgs width is $1.2747$ GeV. The kinetic calculation includes the inverse process, time dilation, an adjustable Higgs thermal-mass threshold and a small quartic relaxation proxy. For $m_H(T)=0.4T$ the two-body channel opens around $3.52\times10^8$ GeV, well before the $10^7$ GeV visible entropy release.

A thermal radial population begins with 0.530% of the total energy. An initially empty population rises to 0.467% at its peak through production in the modeled channels. Both populations disappear by the final common-density slice. The signed radial-energy residual there is below $3\times10^{-21}$ of the total, at the numerical floor. At fixed normalization of the initial scale factor, the representative radial history has 0.130% more final visible comoving entropy than the otherwise identical no-radial run. This comparison includes the response of the other components and the Yukawa refit. The final curvature power differs by just $-0.0079\%$ from the preceding symmetry-aware vector calculation at fixed initial perturbation power.

| Tested change | $\Delta N_{\rm eff}$ | Curvature power / original two-bath reference |
| --- | ---: | ---: |
| No extra Higgs thermal mass | 0.10712618 | 0.973279 |
| $m_H/T=0.25$ | 0.10712619 | 0.973247 |
| $m_H/T=0.40$ | 0.10712618 | 0.973193 |
| $m_H/T=0.60$ | 0.10712618 | 0.973078 |
| $m_H/T=0.40$, initially empty scalar | 0.10712618 | 0.973270 |
| $m_H/T=0.40$, refined momentum and collision tables | 0.10712619 | 0.973191 |

## The hidden channel

The radial mass is below a *single* vacuum vector pole. The tree-level channel with two virtual vectors is therefore integrated over both off-shell pair masses. With $x=s_1/m_\phi^2$ and $y=s_2/m_\phi^2$, the domain is $\sqrt{x}+\sqrt{y}\le1$, including both pair orderings with one identical-vector factor. The spin numerator after including the two spectral factors is $2xy+(1-x-y)^2/4$. Independent nested and Gauss quadratures give an inclusive vacuum width of $4.7062\times10^{-7}$ GeV. Equal visible and hidden vector-current widths split the energy in this channel equally on average, giving a hidden energy fraction of $1.85\times10^{-7}$ relative to the combined vacuum widths. A first-party Claude Code check on the Pro using `claude-opus-5-5` independently reproduced the convolution, ordering factor and $m_\phi^7$ contact scaling. The kinetic run uses energy-weighted effective visible and hidden reservoirs for this small channel. [Reference treatment of off-shell vector pairs and interference](https://arxiv.org/abs/1912.02010)

The leakage stress test retains the estimated channel even when the Higgs two-body phase space is blocked, and multiplies the corresponding width by 100. Its calculated final $\Delta N_{\rm eff}$ differs from the nominal value by less than $3\times10^{-10}$. The scalar and vector continuity audit closes within $5\times10^{-8}$ in log density in the reported runs. The calculation leaves open gauge production of the scalar in the restored phase, transitions between physical polarizations, loop-induced channels, identical-fermion interference, and a consistent finite-temperature symmetry-sector free energy and collision kernel. The tiny tree-level branch cannot be used as an inclusive bound from the full theory.

[Numerical receipt](radial-results.json). Use `python active_mediator.py --start 300 --transition 1e10 --higgs-thermal .4 --history` for the reference calculation. Add `--radial-empty`, `--radial-leakage-scale 100` or `--nodes 96 --refine` for controls. The run used CPU on the MacBook Pro.

[Follow-up on radiative mixing, MeV thermal exchange and the ACT likelihood](mixing/README.md)
