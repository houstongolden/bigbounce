# Magnetic Weyl tensor of a single transverse shift

Take signature (−+++), spacetime volume form ε₀₁₂₃=+√(−g), and Kᵢⱼ=−½ Lₙγᵢⱼ. Measure the magnetic Weyl tensor with the future normal to uniform-field slices of a scalar with timelike gradient. Choose the field homogeneous in these coordinates. The normal has conformal components n^μ=a⁻¹(1,−Gⁱ) to linear order. A change of observer can mix electric and magnetic parts. We adopt the right dual Bᵢⱼ=nᵝnᵛ Cᵢᵦᵣₛ εʳˢⱼᵥ/2. The Codazzi equation gives Bᵢⱼ=ε₍ᵢ{}ᵏˡ DₖKₗⱼ₎, with the spatial volume form induced by n. The additional Ricci/momentum term in the unsymmetrized expression is antisymmetric. This convention follows [Munoz & Bruni, Eqs. 2, 10, 15–16](https://arxiv.org/pdf/2211.08133).

Specify the metric to first order as ds²=a²[−dη²+2Gᵢ dxⁱdη+δᵢⱼdxⁱdxʲ]. Thus the ADM shift is +Gⁱ, lapse a, and
Kᵢⱼ=−a′δᵢⱼ+(a/2)(∂ᵢGⱼ+∂ⱼGᵢ).
The background term has zero spatial curl. In orthonormal spatial components,

B̂ᵢⱼ = [∂ᵢ(curl G)ⱼ+∂ⱼ(curl G)ᵢ]/(4a²).

For G=G₀ e cos(k·x), with unit transverse e and t=k̂×e, the cosine coefficient is −G₀ k²(k̂ᵢtⱼ+tᵢk̂ⱼ)/(4a²). Define the Fourier vector projection Vᵢ=(δᵢⱼ−k̂ᵢk̂ⱼ) B̂ⱼₗ k̂ₗ. Its signed cosine amplitude along t is −G₀k²/(4a²). The tensor is purely vector-type for this mode. Its squared norm is G₀² k⁴ cos²(k·x)/(8a⁴), with spatial mean G₀²k⁴/(16a⁴). The sign refers to this shift, orientation and dual. For comoving length units the tensor has dimensions of inverse physical length squared.

**Numerical check.** On the 2π periodic cube set k=(1,2,2), e parallel to k×ẑ, G₀=0.02 and a=2. Fourth-order centered differences first construct K and then take its symmetrized spatial curl. A separate spectral implementation constructs the linear four-dimensional Riemann component and Ricci subtraction in the conformal metric, takes the right dual and uses conformal covariance to convert to the physical orthonormal basis. It treats the conformal shift as time independent for this check. The predicted signed vector amplitude is −0.01125 and mean B² is 0.0001265625. The spectral component error is below 2.3×10⁻¹⁵. The finite-difference maximum error falls from 2.38×10⁻⁴ to 1.58×10⁻⁵ to 9.99×10⁻⁷ at 16³, 32³ and 64³. Doubling k multiplies mean B² by 16; doubling a divides it by 16. Replacing e with k̂ makes the shift a pure scalar gradient. Its spectral magnetic tensor vanishes within 3.1×10⁻¹⁵, and its finite-difference residual converges to zero. This is a kinematic metric test without an assumed matter solution for that shift.

**What remains for a scalar-induced magnetic curvature.** If G is sourced at second order, this linear map supplies only its vector-metric contribution to B at that order. One must evaluate the quadratic scalar pieces of the lapse, shift, spatial metric and K (including products in the Lie derivative), the spatial connection acting on first-order K and the perturbed volume form and index raising. The observer must be the same physical field normal in both descriptions, including its first-order tilt coupling to the first-order electric Weyl tensor when changing slicing. Include any other second-order metric contributions before taking the vector projection; the total squared tensor can also contain a tensor-mode contribution. The leading magnetic norm is fourth order in the scalar amplitude and includes interference between the contributions to the second-order tensor. Vanishing first-order scalar B does not test these terms or establish a backreaction threshold.

[NumPy replay](check.py) · [All measured components summarized by error, norm and signed projection](results.json).

## A quadratic scalar pair on a uniform-field slice

For a concrete field-normal observer, two first-order scalar modes give nonzero magnetic Weyl curvature at their sum even when the prescribed transverse shift vanishes. With the shift specified below, their vector components interfere destructively. The benchmark uses a deterministic metric on one slice, with no Gaussian ensemble or evolution of the induced vector.

Use τ=−1, a(τ)=τ², c_s=1, p=(1,1,0), q=(0,1,2) and k=p+q. In units where the cube has side 2π and a=1 on the test slice, set ζ=ε Re[Σ Aⱼ exp(i kⱼ·x+iθⱼ) mⱼ(τ)/mⱼ(−1)], with (A,θ)=(1,0),(0.7,0.4). The time dependence m=exp(−iωτ)(1−i/(ωτ))/τ², ω=|kⱼ|, is the full dust mode of Eq. 8. Its complex normalization merely fixes a real classical wave and its time derivative. Take α=ζ′/ℋ and β=−ζ/ℋ+(3/2)∂⁻²ζ′ from Eq. 35. The ADM quantities are N=a exp(α), γᵢⱼ=a² exp(2ζ)δᵢⱼ and Nᵢ=a²(∂ᵢβ−Gᵢ). Relative to the preceding linear example, the paper defines G with the opposite shift sign. Set G=0 or G=ε² e cos(k·x+0.4), with e the unit vector parallel to k̂×ẑ; set the spatial tensor perturbation to zero. The scalar fields follow the specified linear solution. The gravitational vector is prescribed on the slice; no retarded initial condition, independent second-order metric solution or vector-source equation fixes it here. [Zhu & Chen, Eqs. 8, 30–35](https://arxiv.org/html/2409.09458v3).

For each finite amplitude the first calculation constructs Kᵢⱼ=(DᵢNⱼ+DⱼNᵢ−∂τγᵢⱼ)/(2N) and its symmetrized spatial curl, retaining the full lapse, connection, inverse metric, volume form and orthonormal basis factors. The second constructs the four-metric, its inverse and spacetime Christoffel symbols. It differentiates the metric in conformal time with a fourth-order stencil of step 0.0002, builds Rᵢₙⱼₗ from spatial derivatives of the spacetime connection plus its products, contracts the mixed Ricci component, subtracts traces and takes the dual in the normal tetrad. The two implementations share the input metric and Fourier spatial differentiation. The second uses neither extrinsic curvature nor its curl. The normal is computed from the full inverse metric. This includes the observer shift without adding a separate boost correction.

Volume-average Fourier coefficients refer to the positive k mode. With V=(I−k̂k̂ᵀ)B̂(k)k̂, the leading contributions to |V|²/ε⁴ are:

| Scalar geometry | Prescribed shift | Interference | Combined |
|---:|---:|---:|---:|
|0.1598927004|1.2656249995|−0.0978199063|1.3276977936|

For the full tensor at that same mode, Σᵢⱼ|B̂ᵢⱼ(k)|²/ε⁴ is 2.99213767 for scalar geometry alone and 5.32774786 combined. These are individual Fourier-mode norms, without summing the conjugate mode or integrating over space or wavenumber. Squared tensor/vector units are inverse physical length to the fourth power.

Meshes of 12³, 16³ and 24³ and amplitudes 0.01, 0.005 and 0.0025 were checked. At 24³ both frame-projected curvature calculations agree elementwise at better than 5×10⁻¹² after dividing by ε². Since the sum wave has no odd-order contributions for these independent lattice vectors, extrapolating the complex tensor linearly in ε² removes the leading finite-amplitude error. The extrapolated shift contribution recovers the analytic single-wave vector to 2×10⁻⁹ absolute. The result establishes quadratic scalar curvature and its interference for this observer and specified metric. A prediction for a contracting cosmology requires its dynamically sourced vector and appropriate tensor and initial data.

[Independent curvature calculations](quadratic.py) · [Complex tensor and projections by resolution and amplitude](quadratic-results.json).

## Fixing the sum-mode shift from the momentum constraint

On the same uniform-field slice a single minimally coupled scalar with timelike gradient has zero spatial momentum in its normal frame. Impose the transverse part of Mᵢ=DⱼKʲᵢ−DᵢK=0 at the nonzero sum mode. For the minus-G convention the shift changes Kʲᵢ by −(∂ʲGᵢ+∂ᵢGʲ)/(2a) at the order needed. Its transverse momentum response is therefore +k²Gᵢ/(2a), which fixes the complex coefficient G(k)=−2a P⊥M_scalar(k)/k². Free linear scalar contributions at second order are longitudinal and a transverse-traceless metric mode has zero linear divergence here.

Computing M from the full nonlinear spatial metric and K, extrapolating its quadratic coefficient and substituting this **fixed** shift back into the metric gives the following helicity-one result at p+q:

| Contribution | Projected squared norm divided by ε⁴ |
|---|---:|
| Scalar geometry alone | 0.15989270 |
| Constrained shift alone | 0.04325239 |
| Interference | −0.16541722 |
| **Combined** | **0.03772787** |

The unshifted transverse momentum coefficient has norm 0.41594417. On the 24³ lattice the residual norm divided by ε² falls from 5.490×10⁻⁵ to 1.372×10⁻⁵ to 3.431×10⁻⁶ as ε is halved twice. Its leading quadratic coefficient thus cancels under the same amplitude refinement. The independently constructed spacetime Weyl projection agrees within 1.3×10⁻¹¹ on the finest-amplitude 24³ calculation. The projection norm uses one positive Fourier mode and a single contraction with k̂. Its corresponding vector-type contribution to the tensor norm is twice the listed value.

This solves the transverse momentum constraint at one mode, conditional on the specified scalar data and field-normal observer. It does not specify a retarded vector initial value, satisfy all components of the nonlinear constraints, evolve through a bounce, or determine an ensemble backreaction. [Constraint code and substitution check](constrained.py) · [Complex shift and all convergence measurements](constrained-results.json).
