# Primordial helium and the charged radiation benchmarks

For the direct charge (10^{-9}e), an expansion-only PRIMAT table gives a helium mass fraction of **0.25296** at (omega_b=0.02237). Following the heat transfer and reactions gives **0.24980** at the same density. When propagated into the joint CMB, lensing and DESI BAO calculation, the nuclear-network result gives (Deltachi^2=32.81), compared with 37.59 when using the PRIMAT table and rescaling the massive-neutrino temperature. The two low-charge benchmarks still differ by just 0.04 in the coupled calculation.

![CMB likelihood differences and helium predictions by benchmark](helium-likelihood.png)

| Benchmark | Fixed helium | PRIMAT table | PRIMAT with neutrino heating | Coupled network |
| --- | ---: | ---: | ---: | ---: |
| Zero extra radiation | 0 | 0 | 0 | 0 |
| Hidden bath, zero direct charge | 2.58 | 3.83 | 3.83 | 3.77 |
| Direct charge (1.36	imes10^{-10}e) | 2.88 | 4.07 | 3.98 | 3.81 |
| Direct charge (10^{-9}e) | 26.70 | 37.48 | 37.59 | 32.81 |

All entries are joint (Deltachi^2) relative to the corresponding local (Lambdamathrm{CDM}) fit. The fit uses the same ACT and Planck primary spectra, ACT and Planck lensing and DESI DR1 BAO as the [fixed-helium comparison](../joint-likelihood.md). Primordial abundance observations were left out of the likelihood. The fitted baryon densities and associated light-element predictions are provided in [comparison.json](comparison.json). The charge values are fixed examples drawn from the original thermal calculation.

## Coupled calculation

PRyMordial supplies finite-temperature plasma thermodynamics, thermally averaged weak neutrino exchange, recomputed neutron–proton rates and the PRIMAT nuclear network. All active neutrinos share its effective neutrino temperature. The hidden fluid has its own temperature. A positive current (Q) transfers energy out of the electromagnetic plasma into the hidden fluid, while a positive weak current (W) transfers plasma energy into standard neutrinos.

[
dot
ho_{
m em}+3H(
ho_{
m em}+p_{
m em})=-W-Q,qquad
dot
ho_
u+4H
ho_
u=W,qquad
dot
ho_h+4H
ho_h=Q.
]

The local adapter routes the new current only between the plasma and the hidden sector, enables the SciPy hidden-sector temperature path, and aligns the numerical endpoints for the scale-factor integration. It does not modify the pinned checkout. The (Q=0) standard calculation gives (N_{
m eff}=3.04439). The hidden contribution at zero direct charge is 0.10783, close to the 0.10713 instantaneous-decoupling reference used for initialization. In the large-charge example the network gives (N_{
m eff}=3.60997). Refining the temperature and weak-rate grids and the collision quadrature together changed (Y_{
m He}) by at most (7.2	imes10^{-6}), (N_{
m eff}) by (1.8	imes10^{-4}) and (10^5,{
m D/H}) by 0.0031 across the four points. This measures numerical sensitivity under the same reaction inputs. [PRyMordial paper](https://arxiv.org/abs/2307.07061) · [PRyMordial source](https://github.com/vallima/PRyMordial/tree/725d8a8db3ad5ea2630580d825c9d0d69ed76533)

For the network-based fit, CLASS interpolates helium and the radiation split across (omega_b=0.0215, 0.02237, 0.0245). The active-neutrino temperature ratio rescales the 0.06 eV state's temperature. The accompanying massless density subtracts the massive state's early relativistic contribution, so the model reproduces the network's total (N_{
m eff}) to (5	imes10^{-6}). All four fits remained within the allowed parameter intervals and were evaluated with fresh CLASS spectra and distances. The network test supports the penalty on the specified large-charge example. A continuous charge fit, momentum- and flavor-resolved neutrino transport, and propagation of nuclear-rate uncertainties are needed for a particle constraint.

## Independent methods check

On the Pro Mac, Grok Bot showed the reviewer as You Bot (you.md). It did not disclose the underlying model. With no fitted numbers supplied, the reviewer independently obtained the three continuity equations, identified the temperature and baryon-to-photon histories as inputs beyond late (N_{
m eff}), and recovered the massive-neutrino energy and number density scalings with temperature as (s^4) and (s^3). The signed-in Antigravity Starter model picker listed Gemini 4 Neon and Carbon as unavailable on that plan. Gemini 4 Hydrogen Extra High displayed its quota reset for December 10, 2026 at 5:47 p.m. local time. The calculation ran on the Pro CPU.

## Reproduce

Install NumPy 2.5.5, SciPy 1.18.1 and Numba 0.68.1 for the reaction network and use the [joint-likelihood setup](../joint-likelihood.md) for CLASS and the public datasets. The CLASS `sBBN_2025_primat.dat` table has SHA-256 `ad71e863075374fb1f99161053a35db889047d0eb8efc8834b18b50277eaa01e`.

From the mixing directory, run `python coupled_bbn.py --prym-source <checkout> --charge-history mixing-results.json --output <result>` at each grid density with `--omega-b`. For the convergence run use `--samples 2000 --weak-samples 80 --nodes 80`. Recenter `joint_profile.py` from [the fixed-helium fit](../joint-profile.json) with `--helium-bbn primat`. Repeat with `--charge-history mixing-results.json` for the reheated-neutrino control. Recenter from that control and replace both switches with `--coupled-bbn-grid bbn/omega-0.0215.json bbn/nominal.json bbn/omega-0.0245.json` for the network fit. Run `python summarize_bbn.py bbn` to verify the interpolation and regenerate the comparison and figure.

The [charge scan](charge-scan/README.md) extends these benchmarks and evaluates two diagnostic likelihood contours directly.
