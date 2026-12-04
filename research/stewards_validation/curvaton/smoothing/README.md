# What does a late ekpyrotic phase buy a quasi-dust curvaton?

At fixed observed scalar amplitude, a contracting phase with pressure-to-density ratio w = 3 can change the required bounce density by many orders of magnitude. In the example with the earliest switch below, it suppresses the shear fraction by a million between the switch and the bounce. Yet the initial shear fraction must already be below **3.57 × 10⁻¹⁴⁵** to stay below 1% *before* that smoothing starts. Late suppression cannot justify evolving vacuum modes on an isotropic background through an earlier nonlinear shear epoch.

## One specified metric family

Adopt the effective law 3 M² H² = ρ(1−ρ/ρ_c), reduced Planck mass M, and the usual continuity law. Each constant-w segment has p=2/[3(1+w)], time unit t_j=√3 M p/√ρ_c, ρ/ρ_c=(1+x_j²)⁻¹ and a/a_B=A_j(1+x_j²)^(p/2), where x_j is signed proper time relative to its segment's extrapolated bounce, in units t_j. Choose a_B=1 in the mode calculation. The incoming quasi-dust has w_d=−0.00289956 and p_d corresponding to a vacuum spectator tilt n_s=0.9649. At density fraction f on the contracting branch, switch instantaneously to w_e=3 (p_e=1/6). The stiff phase reaches the bounce; take the expanding branch to be quasi-dust from the bounce onward. At each switch enforce continuity of a,H,ρ. The incoming normalization is A_d=f^[(p_d−p_e)/2]; A_e=A_exp=1. The transition clock origins differ. Pressure and Ḣ may jump, but the test wave equation contains no delta source. There is no microscopic transition or anisotropic quantum-gravity model specified here. [Wilson-Ewing, homogeneous equations 2–6](https://arxiv.org/pdf/1211.6269#page=2) · [Matter-to-ekpyrotic scenarios and anisotropy](https://arxiv.org/abs/1305.5259)

## Absolute mode matching

Specify a canonical massless spectator, constant homogeneous σ̄=0.02 M and the normalized asymptotic positive-frequency Hankel state on the incoming quasi-dust branch. Evolve the continuous pair (δσ, Π=a³δσ̇), with Π̇=−k²aδσ. Define κ=k t_d/a_B, ν=p_d/(1−p_d)−1/2, J=∫(1+x²)^(−3p_d/2)dx over the infinite, uninterrupted quasi-dust history, and C = 2^ν Γ(ν+1)(1−p_d)^[p_d/(1−p_d)] J/(√2 π^(3/2)). The Hankel normalization fixes the incoming growing-mode momentum. At k→0 it gives

    sqrt(P_sigma,osc) = (C/t_d) (κ/A_d)^(3/2−ν) A_d³ I_osc/J ,
    I_osc = ∫ (dt/t_d) (a_B/a)³ .

The factor A_d³ is required by the normalization of the early *momentum*. Using only an integral ratio for the transfer gives the wrong answer. With x_s=√(1/f−1), the integral is the sum of the quasi-dust tail x_s…∞ divided by A_d³, the ekpyrotic integral 0…x_s multiplied by p_e/p_d, the expanding quasi-dust integral 0…1000, and the previously derived radiation integral up to oscillation. Each segment uses its own integrand (1+x²)^(−3p/2). At f fixed, w_e=w_d recovers the original result including its absolute density and pivot.

Thermalize at x_exp=1000 exactly as in the [thermal pivot benchmark](../quasi-dust/thermal-pivot.md), with the same hot degrees of freedom, entropy release and frozen curvaton energy. At each new trial density recompute the actual thermal scale factor, physical 0.05/Mpc pivot and integral to H≈m. Solve A_s=N_s² P_sigma,osc/M² with N_s=20.42481 on the existing flat fixed-radiation decay slice. Each matched case gives sqrt(P_sigma,osc)/M=2.2430 × 10⁻⁶. The residual |δσ̇/(mδσ)| there is below 6.4 × 10⁻⁸ for the three stiff histories. This gives the curvaton-sourced curvature under the single-source assumptions. The adiabatic transfer of an unspecified dominant matter sector cannot be calculated from this metric.

## Competition with shear

For conserved, unsourced test shear (σᵢⱼ ∝ a⁻³) and the specified independent fluid, the ratio R=ρ_shear/ρ_fluid grows by exp[3(1−w_d) N_d] during quasi-dust contraction, then falls by exp[−3(w_e−1) N_e] during ekpyrosis. Prepare the pivot at k/(a|H|)=100. N_d is recomputed with the changed physical pivot and incoming normalization, and N_e = −p_e ln(f)/2. R peaks at the switch. The 1% threshold tests the fraction of *matter* density, not the ratio to H², which vanishes at the bounce. The endpoint suppression extends the assumed free-shear scaling into the effective metric; the pre-switch condition already applies at low density.

| Switch ρ/ρ_c | Matched ρ_c / m_Pl⁴ (unreduced) | Physical pivot κ | N_d | N_e | R_bounce / R_switch | Max R at preparation |
|---:|---:|---:|---:|---:|---:|---:|
| 10⁻² | 1.638 × 10⁻¹¹ | 8.396 × 10⁻²⁵ | 116.45 | 0.384 | 0.1 | 6.82 × 10⁻¹⁵⁵ |
| 10⁻⁶ | 2.628 × 10⁻⁷ | 7.460 × 10⁻²⁶ | 113.60 | 1.151 | 0.001 | 3.71 × 10⁻¹⁵¹ |
| 10⁻¹² | 0.2996 | 2.283 × 10⁻²⁷ | 109.02 | 2.303 | 10⁻⁶ | 3.57 × 10⁻¹⁴⁵ |

The uninterrupted control gives ρ_c=5.893 × 10⁻¹⁴ m_Pl⁴. The 0.2996 result is a conditional scalar normalization on a different incoming history. It does not establish perturbativity near a Planck-density bounce, control of short wavelengths, tensor stability, or a physical realization of the switches. No universal bound on a preceding smoothing stage or nonlinear anisotropic evolution follows.

## Checks

[Run the solver](transfer.py) with NumPy/SciPy to regenerate the [numerical receipt](results.json). The finite-k test directly integrates the normalized complex field and its proper-time derivative through all three metric segments and compares with the analytic momentum solution at thermalization. For each switch, a test mode with k/(a|H|) ≈ 0.005 at the switch agrees within 3.8 × 10⁻⁵ in RMS. The physical pivots have switch ratios below 3.5 × 10⁻²²; comparison at exactly H=0 would be meaningless. For f=0.01 reducing κ from 0.003 to 0.0003 reduces the amplitude discrepancy from 4.37 × 10⁻⁴ to 4.37 × 10⁻⁶. Starting tenfold earlier and tightening tolerances tenfold at κ=0.001 change the amplitude by 1.4 × 10⁻¹¹. The post-thermal contribution uses the conserved-momentum limit, not a finite-k radiation integration.

## Figure: shear before and after the switch

![Three histories grow from shear fractions below 10⁻¹⁴⁴ to one percent at their respective switches. In the final three contraction e-folds the shear fractions fall, while the fluid densities rise toward different matched bounce densities.](smoothing-history.png)

**Figure caption.** Time runs from left to right toward the bounce at zero remaining contraction e-folds. Each line starts with the largest shear-to-fluid density ratio allowed by a 1% ceiling at its switch from quasi-dust to ekpyrotic contraction. Dots mark the switches. Panel A shows shear growth over the full preparation interval. Panel B enlarges the final three e-folds: the earliest switch (purple, at one trillionth of the bounce density) lowers the ratio from 1% to 10⁻⁸. Panel C plots the fluid density itself, in unreduced Planck-density units. Each history has its own bounce density fixed by matching the same observed scalar amplitude. The shear curves assume conserved, unsourced test shear on the prescribed metric.

**Manuscript interpretation.** Panel B alone could suggest that the final suppression suffices to prepare an isotropic bounce. Panel A shows the condition this omits: the earliest switch still requires a shear fraction below 3.57 × 10⁻¹⁴⁵ at pivot preparation. Panel C explains why using a common bounce density would compare different scalar amplitudes. These are conditional histories; the ordinate in A and B is normalized separately to the same switch ceiling.

[Plotted numerical values (CSV)](smoothing-history.csv) · [Regenerate the figure](plot_history.py) · [Matched pivot and density results](results.json)
