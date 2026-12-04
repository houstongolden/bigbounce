# What does an instantaneous pressure change do to short waves?

The high-density example in the [two-stage curvaton calculation](../smoothing/README.md) matches the observed scalar amplitude with a bounce density of 0.2996 unreduced Planck densities. It abruptly ends the stiff phase at the bounce. For **one real massless minimally coupled spectator**, the bounce jump by itself gives a formal high-frequency occupation energy of **1.351 times the bounce density per unit of natural log wavenumber**, redshifted back to the bounce. The frequency required for this asymptotic result is already well above 3.88 unreduced Planck masses. A cutoff near one Planck mass would leave no such controlled band. The coefficient diagnoses a problem with extending the sharp background to short wavelengths. It cannot furnish a physical estimate of the energy in particles.

## Mode matching and dimensions

In conformal time the normalized field v = a δσ satisfies v″ + (k² − U)v = 0 with U = a″/a = a²(2H² + Ḣ). Differentiating the specified Friedmann law with continuity, and taking the limit to the bounce from each side, gives Ḣ = −(1+w)ρ(1−2ρ/ρ_c)/(2M²), where M is the reduced Planck mass. Hence U jumps by ΔU_B = a_B²(w_out−w_in)ρ_c/(2M²) at the bounce. The field and its first conformal derivative remain continuous.

For local frequencies ω_± = √(k²−U_±), normalized oscillator matching gives β = (ω_+−ω_−)/(2√(ω_+ω_−)), up to the time-origin phase. Thus β_k ≈ −ΔU_B exp(−2ikη_B)/(4k²). Far enough from the boundary for an out adiabatic description, the high-frequency occupation term is k⁴|β_k|²/(2π²a⁴) per natural log wavenumber. The angular measure counts one real scalar. Multiplying by (a/a_B)⁴ and dividing by ρ_c gives

    coefficient = (w_out − w_in)² ρ_c / (128 π² M⁴)
                = ½ (w_out − w_in)² (ρ_c / m_Pl⁴).

Here m_Pl² = 8πM². A constant coefficient integrates logarithmically with an upper wavenumber limit. This is the produced occupation term in an adiabatic particle description. The local renormalized stress tensor also requires vacuum subtraction and a treatment of the transition. Abrupt-transition ultraviolet excitation in cosmology is established in prior work. The calculation here applies it to the normalization, curvature scale and two switches in this specific benchmark. [Glavan, Prokopec and Prymidis](https://arxiv.org/abs/1308.5954) · [Related adiabatic subtraction calculation](https://www.sciencedirect.com/science/article/pii/S0370269324004842)

| Density fraction at entry to stiff contraction | Matched ρ_c / m_Pl⁴ | Bounce occupation coefficient | √U_before / (a_B m_Pl) |
|---:|---:|---:|---:|
| 10⁻² | 1.638 × 10⁻¹¹ | 7.385 × 10⁻¹¹ | 2.869 × 10⁻⁵ |
| 10⁻⁶ | 2.628 × 10⁻⁷ | 1.185 × 10⁻⁶ | 0.003635 |
| 10⁻¹² | 0.2996 | 1.351 | 3.881 |

The earlier jump also contributes a phase-dependent amplitude. With the paper's a_switch/a_B = f^(−p_e/2), p_e=1/6 and incoming density fraction f, its signed jump relative to the bounce jump is f^(1−p_e)(1−2f). It is about 0.0211 in the first row and 10⁻¹⁰ in the last. The table isolates the bounce. Later thermalization is outside this two-junction calculation.

## Reproduction and interpretation

Run `python3 check.py` in this directory with standard Python. The script reads the hashed normalization record, evaluates both Planck-unit conventions and compares the asymptotic coefficient with exact local oscillator matching at three frequencies. It checks canonical normalization at each frequency. A separate Pro Codex referee derived the matching factor, the sign of the jump, the two-junction amplitude ratio and the physical curvature scale from the background independently. [Numerical receipt](results.json) · [Calculation](check.py)

A finite-duration transition changes the high-frequency tail. The paper needs a specified interpolation or action, an ultraviolet regime in which its perturbations are meaningful, and a renormalized energy comparison before claiming negligible backreaction. The long-wave matching and early-shear bound remain separate tests.
