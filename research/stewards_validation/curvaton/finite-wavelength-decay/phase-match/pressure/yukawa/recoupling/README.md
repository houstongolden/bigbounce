# A delayed-equilibration curvaton background

The preceding test found a conflict between the late on-shell decay width and a weak thermal force at onset if the fermions share the visible bath from the start. Here the fermions begin at one tenth of the visible temperature, with the same total initial radiation density. The two baths exchange energy according to J ∝ Tᵥ⁵−T𝒇⁵. This effective law conserves energy and drives the baths toward equal temperatures. Late recoupling of an initially colder sector is an established possibility. The exchange coefficient here has no assigned mediator. [Previous common-bath bound](../README.md) · [Late recoupling context](https://arxiv.org/abs/1904.04256)

The sign of J changes automatically when curvaton decay makes the fermion bath hotter. With exchange through scattering cross sections proportional to energy⁻², the assumed temperature scaling of the energy-transfer density is T⁵. We parameterize the coefficient by the linear relaxation rate of a small temperature difference at the reference decay temperature, in units of the reference Hubble rate. The model uses ideal relativistic baths. While the field-induced fermion mass exceeds its bath temperature, the selected run assigns that bath less than 1.6 × 10⁻⁵ of total energy. The diagnostic bounds the associated contribution to the total budget within this model. An interacting fermion equation of state could still change the energy exchange or the fermion occupation history.

The scalar loses its proper kinetic energy to the fermion bath in the resolved stage. The local perturbative width includes the net Pauli factor and the threshold from the field-induced daughter mass. After averaging, the decay sink is the width weighted by the oscillator's kinetic energy. The curvaton, visible and fermion interaction terms sum to zero. The solver uses the vacuum scalar force and bounds the neglected equilibrium thermal force by y²T𝒇²σ/6 at each sampled state. This bound is conservative because the massive-fermion force kernel is bounded above by its zero-mass value. Early nonadiabatic production is outside the on-shell approximation.

Each row independently fits y to the same final expansion at the same total density. The fourth column records the temperature ratio when H equals the **reference** decay width, regardless of the instantaneous model width.

| Exchange rate at reference T | Fitted y | Largest sampled thermal force bound relative to vacuum | Fermion / visible temperature at reference decay | Final temperature ratio |
|---:|---:|---:|---:|---:|
| 0 | 0.00041770 | 3.75% | 2.59 | 3.803 |
| 0.1 | 0.00041612 | 3.72% | 2.53 | 1.942 |
| 1 | 0.00040441 | 3.52% | 2.20 | 1.005 |
| 10 | 0.00036621 | 2.88% | 1.51 | 1.000 |

The weakest passing sampled case uses a relaxation rate of one times the reference Hubble rate. Its final N agrees with the reference to 2.9 × 10⁻¹¹ e-folds at the fitted y. A separate integration obtains H from the Raychaudhuri equation in comoving energy units, avoiding loss of accuracy as H drops. It gives a final N only 8.7 × 10⁻¹² e-folds away from the Friedmann solution. The earlier handoff, finer averaging and tighter solve shift N by 3.5 × 10⁻⁷ e-folds without refitting y.

At fixed fitted y, a homogeneous finite difference along the previous curvaton perturbation direction gives δN/δσ_plateau = 27.56205, compared with 26.95919 for the same initial normalization in the constant-rate model. A tighter calculation changes the derivative by 6.5 × 10⁻⁶. This supplies the large-scale response for a later calibrated mode comparison. The factor of 2.20 between bath temperatures during decay means a one-temperature radiation closure would erase an actual feature of this effective background. A finite-wavelength prediction needs separate density and momentum perturbations, a prescription for collisional momentum exchange and an observable projection. A microscopic model also has to justify the effective exchange, thermalization and absence of substantial early nonadiabatic dissipation.

Run `python recoupling/solve.py` from the parent directory with NumPy and SciPy. [Protocol](protocol.md) · [Numerical receipt](results.json)

Run `python recoupling/figure.py` with Matplotlib to reproduce the [temperature and thermal-force figure](recoupling.png).
