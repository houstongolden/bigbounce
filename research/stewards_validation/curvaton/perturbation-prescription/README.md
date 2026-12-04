# How much tensor growth does a negative gradient coefficient imply?

For the five [matched smooth histories](../smooth-history/README.md), the holonomy-corrected **deformed-algebra** equations give a negative gradient coefficient above half the bounce density. This sign change survives smoothing. It does not, by itself, quantify a tensor amplitude or an instability at observable wavelengths. For the half-width 0.2 history a tensor initialized with unit displacement and zero conjugate momentum at entry reaches **1.04563** at exit at a physical bounce wavenumber of one unreduced Planck mass. The same finite-wavelength initial data on the classical-gradient tensor equation give **0.91217**. These are two specified solutions on the same metric, not vacuum particle counts. [Published comparison of the two prescriptions](https://arxiv.org/pdf/1502.02431)

## Operator and evolution choice

Take the usual effective holonomy function, a sharply peaked isotropic background and one minimally coupled canonical dominant scalar. The [reconstructed field](../canonical-matter/README.md) supplies ρ+P and φ̇ on the prescribed trajectory. The anomaly-free effective constraint calculation gives Ω=1−2ρ/ρ_c multiplying k² for *both* the dominant scalar and tensor Mukhanov equations. In the scalar case z_S=aφ̇/H. At the bounce φ̇ is finite and H crosses zero, so z_S has a pole. In particular z_S″/z_S has a leading double pole. A negative local potential curvature cannot be identified with that gauge-invariant pump. At k=0 the formal curvature solution has derivative proportional to 1/z_S² and an integrable zero at the bounce. At finite k, a regular constrained metric/field formulation or a justified continuation of the singular variable is needed to claim scalar transfer. We evaluate the common principal gradient sign and the exact tensor sector; no dominant-scalar or two-field curvaton spectrum is inferred here. [Constraint algebra](https://doi.org/10.1103/PhysRevD.86.087301) · [Scalar and tensor equations, Sec. II B](https://arxiv.org/pdf/1211.6269#page=3)

For tensors z_T²=a²/Ω; the transformed oscillator is singular at each Ω=0 surface. Use A=a/a_B, κ=kt_d/a_B, dimensionless conformal time τ=ηa_B/t_d and tensor amplitude h. The regular finite-mode system is

    dh/dτ = Ω π/A²,       dπ/dτ = −κ² A² h .

It follows by evolving the flux π=A² h_τ/Ω. We continue h and this flux through the two zeros. Separate numerical Fourier-mode initial-value evolution through an elliptic principal part is a **choice**; it does not guarantee a well-posed continuum Cauchy or quantum-state problem. Boundary conditions replacing that continuation can change the result. The fundamental matrix supplied in the [receipt](results.json) allows any specified linear combination of the two entry data at the chosen cutoff. Entry (h,π)=(1,0) is a diagnostic, not the contracting adiabatic vacuum. A dressed-metric tensor with negligible geometry dispersion and dressed scale factor identified with A obeys the comparison system with Ω=1 throughout. A full dressed calculation also needs the quantum geometry state and its expectation values; analogous scalar dressed potentials involve additional background operators. These prescriptions are alternatives, not approximations guaranteed to agree. [Tensor ultraviolet behavior and dressed-metric assumptions](https://arxiv.org/pdf/1502.02431#page=9)

## Duration, cutoff and integrated response

With ρ/ρ_c=sech² y, the negative interval is exactly |y|<asinh(1). The interval in proper time and its conformal integral L=∫√(−Ω) dτ both depend on the smoothed w. The large-κ growing branch has formal exponential slope L, away from the turning layers. The quantity κL is not the logarithm of the gain of a specified low-k mode. In particular exp(κL) is not used to estimate a cutoff-scale amplitude below.

| Smooth half-width | Proper duration / t_d | L | κL at k/a_B=m_Pl | Exact exit h at cutoff | Classical-gradient exit h |
|---:|---:|---:|---:|---:|---:|
| 0.5 | 1.154 | 0.7557 | 0.2796 | 1.03401 | 0.93140 |
| 0.2 | 1.211 | 0.8077 | 0.3238 | 1.04563 | 0.91217 |
| 0.05 | 1.240 | 0.8351 | 0.3480 | 1.05286 | 0.90066 |
| 0.01 | 1.247 | 0.8426 | 0.3547 | 1.05497 | 0.89735 |
| 0.001 | 1.249 | 0.8443 | 0.3562 | 1.05545 | 0.89659 |

One unreduced m_Pl is an illustrative **maximum physical wavenumber**, checked at the minimum scale factor, not a derived effective-theory cutoff. Since t_d=√3 p_d M/√ρ_c, this choice means κ_max=√3 p_d/√(8πρ_c/m_Pl⁴). At width 0.2 a unit eikonal exponent would require k/a_B=3.09 m_Pl. The physical CMB pivot has κL=1.79 × 10⁻²⁷. Neither number establishes EFT control at the bounce curvature. Choosing a lower cutoff excludes more of the growing ultraviolet band. No inference about high-k energy, a vacuum choice for all k, or a renormalized stress tensor follows without additional inputs.

For the incoming long-wave *growing* tensor vacuum coefficient, a second and different integral governs the answer: h=C₁+C₂∫Ω dt/a³. At the thermal surface we compare that integral with ∫dt/a³ on the same metric and use the same incoming vacuum momentum, since Ω→1 in the asymptotic past. At width 0.2 the ratio of growing-mode amplitudes is **0.9986295** (range 0.99855–0.99872 across widths). The small correction reflects the weight of the long quasi-dust tail relative to the central negative interval. This is not the pure constant-mode entry condition in the table. The thermal surface precedes oscillation and late transfer. The adopted scalar-amplitude fits remain inputs from the prior spectator calculation; a consistent deformed-algebra theory for the coupled dominant and spectator sectors, reheating, initial state and entropy conversion is still required to predict r or scalar stability.

## Checks

Run `PYTHONDONTWRITEBYTECODE=1 python check.py` with NumPy and SciPy. The adaptive flux-system solution preserves the determinant of the fundamental matrix at cutoff; its zero-wavenumber off-diagonal entry agrees with direct quadrature. A separate product of analytic, locally constant generator exponentials at 1,024 and 8,192 cells checks the cutoff result. For width 0.2 their relative errors are 5.0 × 10⁻⁸ and 7.8 × 10⁻¹⁰. A formal diagnostic at κ=50 and 100 gives a logarithmic growth slope 0.80751 versus independently integrated L=0.80766. Both modes lie far outside the illustrative cutoff. The long-wave integral uses the previously matched unmodified integral minus the localized 2ρ/ρ_c correction; the omitted relative correction before y=−40 is bounded by 1.45 × 10⁻³⁴.
