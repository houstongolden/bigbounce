# Electric millicharge and late radiation recoupling

A radiative mixing chain through the $3\times10^8$ GeV vector generates a short-range cross-current, with **zero residue at the massless pole**. A separate direct photon–dark-photon kinetic term is a different parameter. In the tested MeV thermal model a direct hidden electric charge $|q_\chi|\simeq1.36\times10^{-10}e$ spends the remaining $0.00687$ of the benchmark's diagnostic radiation budget. The charge window is a model sensitivity, and the $0.114$ reference is the published primary-CMB upper limit for an adiabatic interacting fluid. [ACT DR6 interacting-radiation likelihood context](https://arxiv.org/html/2503.14454v2#S6.SS5.SSS1)

![Rise in the hidden and free-streaming radiation components versus direct millicharge](millicharge-radiation.png)

## Which operator becomes long range

For Euclidean transfer $Q$ and kinetic links $a=\epsilon_{\gamma V}$, $b=\epsilon_{VX}$, the transverse inverse propagator in the $(\gamma,X,V)$ basis has diagonal entries $Q^2,Q^2,Q^2+M_V^2$ and adjacent links $aQ^2,bQ^2$. If the independent direct kinetic term is zero, eliminating $V$ gives
$$
D_{\gamma X}(Q)=\frac{ab}{M_V^2+(1-a^2-b^2)Q^2}.
$$
Thus $Q^2D_{\gamma X}$ vanishes at $Q=0$. A separate off-diagonal term $\epsilon_{\gamma X}Q^2$ between the massless fields instead gives the pole residue $-\epsilon_{\gamma X}/(1-\epsilon_{\gamma X}^2)$. A direct matrix inversion checks both statements. Even taking both adjacent kinetic links to be 0.01, the cross-current at $Q=10$ MeV has an equivalent electromagnetic charge of $1.11\times10^{-25}e$, and its low-energy contact amplitude is about 0.00531 of the original vector-exchange amplitude. This comparison isolates the *double* adjacent-link chain. Single-link corrections also shift the massive vector's charged-current couplings. [Basis and mass mixing](https://arxiv.org/abs/1409.2082)

The light field content has no one-loop field carrying both visible and dark massless charges. The muon–tau threshold produces a photon-to-vector mixing contribution of magnitude $4.56\times10^{-4}$ in the low-momentum limit when the high-scale adjacent value is zero. The hidden fermion contributes a one-log $X$–$V$ coefficient $2.80\times10^{-4}$. Counterterms for both adjacent mixings depend on matching. Neither neighboring threshold is a calculation of the independent direct mixing. [Muon–tau threshold and matching](https://arxiv.org/abs/2108.12440)

In the vector-only connection between the sectors, a correlator between $X$ and the massive-vector insertions in the vectorlike hidden sector needs an odd number of vector insertions. The single-vector bridge is reducible and has the propagator above. A candidate irreducible contribution uses three bridges and two current boxes, giving four-loop topology. Coupling counting gives $8.8\times10^{-19}$ before charge traces, integrals, thresholds and logarithms. This is neither a calculated renormalized mixing nor a general bound. Visible muon–tau interchange would cancel odd visible traces in the exact symmetry limit. The actual lepton Yukawas break that degeneracy, and the Higgs portal and a possible ultraviolet threshold add separate matching contributions. For illustration, an opposite-charge Dirac threshold pair with unit charges and otherwise vanishing direct matching would need $\lvert\ln(m_1/m_2)\rvert$ of order $9\times10^{-8}$ to reach the diagnostic direct mixing below. This sensitivity motivates a UV symmetry analysis. First-party Claude Code on the Pro, using `claude-opus-5-5`, independently checked the inverse matrix, pole residue and candidate three-bridge topology.

## MeV calculation and what the charge threshold means

Start at 20 MeV with the hidden temperature chosen to reproduce $0.10712618$ of dark radiation at zero direct coupling. Use a finite-mass Fermi electron equation of state, photons, instantaneous neutrino decoupling at 2.3 MeV in the central run, and relativistic hidden fermions and gauge bosons. Evolve visible entropy and the hidden energy density down to 5 keV. The separate neutrinos then retain the effect of photon cooling after their split. In the electron collision integrals, use Maxwell–Boltzmann statistics with exact electron mass and kinematics, forward-minus-inverse annihilation, and the finite-mass elastic energy transfer. The spacelike propagator is screened by static visible and hidden electric responses. The elastic integral reduces to one invariant integral using the massive electron's exact energy range at each pair invariant; its massless limit independently agrees with the geometric-temperature transfer formula. [Collision-integral conventions and quantum-statistical limitations](https://arxiv.org/abs/2001.04466)

| MeV transmission model | Charge magnitude in units of $e$ at the diagnostic budget |
| --- | ---: |
| Central, two static Debye poles | $1.3561\times10^{-10}$ |
| Half the screening masses | $1.1863\times10^{-10}$ |
| Twice the screening masses | $1.5907\times10^{-10}$ |
| Annihilation only, classical kernel | $2.5769\times10^{-10}$ |
| Annihilation only, $1/16$ phase-space factor | $1.0308\times10^{-9}$ |

The final row multiplies the classical electron-pair source by the pointwise lower ratio of the Fermi–Dirac net factor to its Maxwell–Boltzmann form for four zero-chemical-potential fermions at given incoming energies. It is a deliberately loose control with the same quasiparticle matrix element. It leaves out scattering altogether. The central threshold changes by about 0.013% when the momentum quadrature doubles and about 0.7% if the instantaneous neutrino split is moved to 1.8 or 3.0 MeV. This split bracket does not replace a spectral neutrino transport calculation. The MeV run treats the chosen starting temperature ratio as input and leaves out transmission at earlier temperatures; it also leaves out transverse collective modes and residual-electron effects at much later times.

At the central threshold the hidden contribution rises from 0.107126 to 0.110977, and photon cooling raises the effective free-streaming contribution by 0.003023 relative to the no-mixing calculation. Adding the increases gives $0.006874$. The two perturbation responses are distinct in the CMB. In particular, treating all of the increment as a fluid would not reproduce the radiation state in this calculation.

## Conditional ACT DR6 likelihood evaluation

The local CLASS run maps hidden radiation into a perfect fluid and adds the photon-cooling increment to ultrarelativistic free-streaming radiation, keeping one standard 0.06 eV neutrino species. The ACT collaboration's DR6 lite TT/TE/EE likelihood uses 135 selected bandpower bins in this run. ACT calibration and polarization calibration are profiled, with the ACT dipole prior. At fixed Planck-like background the acoustic displacement dominates the fixed-$H_0$ result. Matching the angular acoustic scale removes much of that apparent penalty. A local response then varies $\omega_b$, $\omega_c$, $n_s$, $\ln A_s$ and the acoustic scale, holding optical depth and helium fixed. Fresh nonlinear CLASS spectra at each locally fitted cosmology yield the last column. [ACT DR6 lite likelihood implementation](https://github.com/ACTCollaboration/DR6-ACT-lite)

| Scenario | Fixed $H_0$ $\Delta\chi^2$ | Fixed acoustic scale $\Delta\chi^2$ | Local cosmology fit, exact spectra $\Delta\chi^2$ |
| --- | ---: | ---: | ---: |
| Zero extra radiation | 0 | 0 | 0 |
| Hidden fluid at zero direct millicharge | 185.82 | 20.57 | 1.09 |
| Charge that uses the diagnostic radiation budget | 210.01 | 21.87 | 1.22 |
| Charge $10^{-9}e$ | 4796.44 | 187.21 | 8.41 |

The two smallest-charge cases differ by only 0.14 in this local ACT-only evaluation. Fixing the cosmology would greatly overstate that difference. These are conditional likelihood values, not a posterior or a confidence bound. A [joint radiation analysis](joint-likelihood.md) adds Planck spectra, ACT and Planck lensing, and DESI DR1 BAO. BBN consistency, modified neutrino transport, and a fully nonlinear joint fit remain open. The reference includes pinned CLASS and ACT-lite source revisions, data hashes, and spectra hashes. See [ACT likelihood receipt](act-results.json).

[Machine-readable thermal results](mixing-results.json). Run `python mev.py` for the default calculation, `python propagator.py` for the pole and threshold checks, or `python mev.py --annihilation-only` to remove elastic transfer. All runs used the MacBook Pro CPU.

For the likelihood check install the official ACT DR6 lite package and its data, then pass their package root and a CLASS executable to `act_slice.py`. Run once at fixed $H_0$ and once with `--matched-acoustic-scale`. Pass the acoustic-scale receipt and its spectra directory to `act_profile.py --slice ... --slice-spectra ...` to rerun the local response and exact readback. Both scripts keep generated spectra under the output directory supplied by the caller.
