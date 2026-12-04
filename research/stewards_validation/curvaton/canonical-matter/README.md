# Which matter field produces the smooth high-density history?

A single canonical scalar can realize the dominant homogeneous matter trajectory of the [smooth quasi-dust and stiff benchmark](../smooth-history/README.md). Its reconstructed potential gives a new control check. For half-width 0.2, the observed scalar normalization selects ρ_c=0.332073 unreduced Planck densities. At the bounce the potential has **V,φφ = −41.335 ρ_c/M²**, so its local curvature scale √|V,φφ| is **18.57 unreduced Planck masses**. Widening the ramps to 0.5 lowers the scale to 7.56 for its matched density. Specifying smooth matter does not establish an effective description at those scales.

## Constructing the action along the solution

Use signature (−,+,+,+) and the matter Lagrangian −½gᵘᵛ∂ᵤφ∂ᵥφ−V(φ). The background stress gives φ̇=+√[(1+w)ρ] and V=(1−w)ρ/2. The effective Friedmann law supplies the background metric. With ρ=ρ_c sech²y, the proper-time Jacobian in the smooth solver gives

    φ(y) − φ(0) = (2M/√3) ∫₀ʸ [1+w(z)]^(−1/2) dz,
    V(φ(y)) = ½ [1−w(y)] ρ_c sech²y.

Since 1+w stays positive, φ(y) is strictly increasing. These equations define a single-valued potential through the bounce, including the negative potential required when w>1. Conservation of the reconstructed scalar stress implies its homogeneous Klein–Gordon equation because φ̇ is nonzero. The massless spectator used for the scalar-amplitude match is a separate field. Its background is taken subdominant. Reconstruction of canonical scalar matter in an effective loop quantum cosmology background is established; the quantitative question here is the price of precisely the pressure and normalization used in this history. [Cai and Wilson-Ewing](https://arxiv.org/abs/1402.3009)

A smooth single-valued *barotropic* p(ρ) cannot give this trajectory across the bounce. Densities agree at +y and −y while pressures differ inside the central ramp. The path derivative ṗ/ρ̇=w−w′/(2 tanh y) has a pole there because w′(0)≠0. A canonical scalar has a regular kinetic term and unit rest-frame propagation speed on a classical fixed metric. Reading the path derivative as that physical propagation speed would misidentify the problem.

## A check on the shortest matter scale

Differentiating V twice with respect to the monotonic φ at y=0 and using w″(0)=0 gives

    V,φφ(0) = [3ρ_c/(4M²)] [w(0)² − 1 − w′(0)²/4].

The compact step in the source obeys w′(0)=−(w_e−w_d)/h. Even as the matched amplitude approaches the sharp-history answer, the potential curvature grows as h⁻². M is the reduced Planck mass, and m_Pl=√(8π)M.

| Transition half-width h | ρ_c / m_Pl⁴ | V,φφ(0) M²/ρ_c | √abs(V,φφ(0)) / m_Pl |
|---:|---:|---:|---:|
| 0.5 | 0.38977 | −5.83 | 7.56 |
| 0.2 | 0.33207 | −41.33 | 18.57 |
| 0.05 | 0.30731 | −675.37 | 72.22 |
| 0.01 | 0.30112 | −16906.70 | 357.70 |
| 0.001 | 0.29975 | −1690762.64 | 3568.96 |

The characteristic scale is a local derivative of the reconstructed potential. Its value is a concrete challenge to a low-cutoff matter description. It cannot determine the gauge-invariant mode mass, net tachyonic amplification, strong-coupling scale or renormalized stress. Those require the gravitational and perturbation dynamics and a controlled domain for the effective theory. A canonical scalar with ordinary flat Einstein gravity and this positive kinetic term alone cannot produce the assumed bounce.

[Reconstruct the potential](check.py) · [Field and potential samples](potential.csv) · [Numerical checks](results.json). Run with the smooth-history NumPy/SciPy environment. For each width, the program checks the homogeneous field equation at 322 points across the two ramps and measures V,φφ by finite differences after independently inverting φ(y). The largest relative discrepancy between analytic and finite-difference potential curvature is below 1.5 × 10⁻⁹. The largest scaled field-equation residual is below 8 × 10⁻⁷.

An independent first-party Claude Code Sonnet 5.5 review on the Pro reproduced the monotone-field derivative, sign, curvature coefficient and Planck conversion at h=0.2 from the local background equations. Two additional suggestions in that review fall outside the calculation. Extrapolating the central slope until w crosses −1 contradicts the bounded transition profile. The Hubble rate itself vanishes at the bounce; specifying a comparison to gravitational curvature requires Ḣ or another explicit curvature scale.
