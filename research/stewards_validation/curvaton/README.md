# Continuous quadratic curvaton decay

Run `python3 continuous_decay.py` using standard Python 3. The benchmark fixes σ/Mpl = 0.02 and Γ/m = 1.924693363427238e−9. This rate gave a sudden-decay density fraction 3ρσ/(4ρr+3ρσ) = 0.60 at H=Γ on an undecayed background.

We start on a flat slice with fixed radiation density and scale factor for every perturbed field value. The unperturbed H=m at initialization. Densities are measured in units of 3 Mpl² m². The initial spectator density is σ²/6 in these units with σ expressed in reduced Planck units. The spectator is treated as oscillation-averaged dust from this common initial slice, with constant Γ into a single thermalizing radiation fluid. No local H=m slicing shift is imposed.

RK4 integrates du/dN=Γ/H and d(ρr a⁴)/dN=(Γ/H)ρσ a⁴, where ρσ ∝ exp(−3N−u). The late uniform-density expansion equals ln(ρr a⁴)/4 plus a common constant. Five-point field differences give the linear transfer efficiency r_eff=3σN′/2 and the single Gaussian source conversion fNL=5N″/(6N′²).

The continuous solution gives r_eff=0.61274435 and fNL=−0.32936930. The sudden-decay result at the same rate is −0.08333333. Substituting the measured linear efficiency into the sudden-decay formula gives −0.13728445, so the efficiency alone misses the nonlinear response. Conditional on row 15 S1 initial-power assumptions, the tensor ratio becomes 0.01916. A separate independent Gaussian adiabatic source dilutes the conversion bispectrum by the square of the spectator power fraction.

Extending from 12.5 to 13 e-folds and doubling integration steps changes fNL by less than 10⁻⁸. Halving the field step at 12.5 changes it by less than 4×10⁻⁹. The residual matter/radiation ratio at 12.5 is below 2×10⁻¹⁶. The script prints each refinement. This benchmark establishes a post-bounce transfer map only. The initial field, Gaussianity, negligible oscillation-onset corrections, pre-bounce spectral normalization and absolute mass scale require independent physical inputs.

## Relation to prior work

This is a numerical benchmark for the parameter choice in the [row 15b entropy-sector investigation](../../track_a3_multichannel/row15b_entropy_sector/ROW15B_ENTROPY_SECTOR_2026-09-04.md). The sudden-decay comparison uses the quadratic single-source expression of [Sasaki, Väliviita and Wands](https://arxiv.org/abs/astro-ph/0607627). Their paper already treats continuous decay. The calculation here checks the consequence for this parameter choice.

### A sign test for the decay approximation

![Predicted conversion non-Gaussianity under two treatments of the same decay rate](decay-scan.png)

Varying Γ at fixed initial σ/Mpl=0.02 and fixed initial radiation, the sudden-decay calculation crosses zero at Γ/Γref=1.13925. Integrating the continuous decay crosses zero at 1.86014, where Γref/m=1.9246933634×10⁻⁹. Between these two rates the approximations predict opposite signs for the dimensionless conversion fNL. Doubling the integration resolution moves the continuous root by less than 10⁻⁸ in Γ/Γref. No measured sky data enter this calculation. It concerns a post-bounce fluid approximation and single-source conversion; it cannot distinguish contraction from inflation. Continuous-decay non-Gaussianity is established prior work. The bracket and reproducible inputs test this lab's parameterization. [Existing theory](https://arxiv.org/abs/astro-ph/0607627)

Run `python3 decay_scan.py` to regenerate the [37 samples](decay-scan.csv) and [root refinements](decay-roots.json), then `python3 plot_decay.py` with Matplotlib. The shaded band marks disagreement in predicted sign. It is not a statistical uncertainty band.
