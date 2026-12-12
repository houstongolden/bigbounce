# Expansion on two uniform-field slices

Use the [axial benchmark](../../../papers/axial-constraint-transfer/main.tex) at 7198aeb0, its positive profile, and a real axial mode with unit spatial norm. Work at fixed background, field endpoints and nonzero comoving k. The slicing, the normal direction and the use of the unscaled local trace matter. An arbitrary time-dependent rescaling of the output would change the gain.

## Action and boundary

Write V for background volume and U for the potential. Expand in a bookkeeping amplitude e. Use transverse metric exponent e ζ cos(kz), lapse 1+e α cos(kz), shift e ξ sin(kz)/k and unperturbed longitudinal spatial metric. The mixed extrinsic-curvature eigenvalues times the lapse are P,P,L with

    P = p + e ζ̇ cos(kz) + e² ξζ sin²(kz)
    L = ℓ − e ξ cos(kz).
    R³ = q [4 e ζ cos(kz) − 6 e² ζ² sin²(kz)].

Here the R³ line denotes the spatial Ricci scalar. The shift-advection term in P contributes even after spatial averaging. The density divided by V is the transverse exponential times

    −(P²+2PL)/N + N K(X/N²,φ) + b(2P+L)/(3N³) + N F(X/N²) R³/2,

where X=y²/2 and b=γy³ refer to the background. Normalize the averaged quadratic form by the spatial mean of cos². Equivalently start with the real orthonormal mode, integrating over a fixed coordinate cell. Denote the homogeneous expression inside the exponential by L₀ and its derivatives at background by L_P and L_N. The lapse equation gives L_N=0. Variation of the transverse scale gives (V L_P)̇ = 2V L₀. The terms 2 L₀ ζ² + 2 L_P ζ ζ̇ thus contribute d(V L_P ζ²)/dt to the action density before dividing by V. Dropping this derivative fixes the momentum convention. [Exact symbolic checks](action.py) expand the quadratic form, verify both background identities and recover the manuscript generator. They start at the stated ADM action.

In this convention Π = 2 V (−ζ̇+Bα+ξ) is the canonical momentum. Put n=Vᵢ|Hᵢ|, m=Π/(2n) and w=n/V. Then {ζ,m}=1/(2n). With Δ=ℓ−p, D=p−b/2, B=2D+Δ, J=(D+Δ)Δ+Gq, G=F−2XF_X,

    ζ̇ = Δζ + Dα,    Cα = Dwm − Jζ,    ξ = wm + ζ̇ − Bα,
    w ṁ = Fqζ + Gqα − Δξ,
    C = X(1−g+30X) + 3Hb + 3b²/4.

These formulas follow from the two auxiliary equations and the momentum definition at every D, including zero. Given ζ,m, solve for α using C, then for ζ̇, then ξ. The on-constraint canonical one-form is Π dζ in this boundary convention. Neither auxiliary field has a velocity. The two-dimensional regular transfer is traceless in its generator and has unit determinant. This is a reduced Hamiltonian statement. No identification with a covariant source prescription is required.

## A geometric change of coordinates

The perturbation of the trace of the extrinsic curvature on the chosen slice is

    δK = 2ζ̇ − ξ − 3Hα = Δζ − wm − 3bα/2.

At each endpoint define τ=3b/(2C), W=w(1+τD), S=τ/W. Both W values are strictly positive. With κ=Δ/w+S(Δ²+Gq) set χ=m−κζ. Substitution gives δK=−Wχ. This triangular transformation preserves the bracket. Carrying both endpoint maps along with a canonical boundary change m′=m+λζ, κ′=κ+λ leaves χ unchanged. Changing which two slices are compared is a distinct operation.

Write the transfer in (ζ,χ) as [[A,B₁],[C₁,E]]. Then

    2n {δKₒ, δKᵢ} = Wₒ Wᵢ C₁.

The sign uses exit first. Equivalently C₁ measures the effect on χₒ of adding curvature at fixed χᵢ. It depends on the dynamics, not on a distribution of input amplitudes. If C₁=0 then AE=1, hence δKₒ=λ δKᵢ for every solution with λ=Wₒ/(Wᵢ A). Conversely proportionality forces C₁=0. If C₁≠0, holding χᵢ fixed and varying ζᵢ changes δKₒ.

For any finite symmetric input covariance Σ in (ζᵢ,χᵢ), the two-time covariance determinant is (WᵢWₒ C₁)² det Σ. Use the symmetrized covariance for linear Heisenberg operators on this prescribed background. At a root the variance ratio equals λ² for any state of finite nonzero incoming variance. A deterministic input with δKᵢ=0 gives zero at both ends and has no such ratio. The transfer remains invertible, and a positive definite covariance retains strictly positive exit variance. This does not select a vacuum or imply loss of degrees of freedom, decoherence or a power-spectrum zero.

## Interval test

Let x=r², r=k/(a∥ᵢ |Hᵢ|) for k>0, q=q₀x and q₀ᵢ=Hᵢ². Proper time gives q̇₀=−2(H+2s)q₀, with w/s constant on this positive-shear branch. Use h=m/ζ−Δ/w and a=Dwh−Δ²−Gq. For the first transfer column the following regular initial value problem can be solved before reconstructing ζ.

    hᵢ = Sᵢ(Δᵢ²+Gᵢqᵢ),    log ζᵢ = 0,
    w ḣ = Fq − 3Δ² − 2Δwh − a²/C,
    (log ζ)̇ = Δ + Da/C,
    w (∂ₓh)̇ = Fq₀ − 2Δw ∂ₓh − 2a(Dw ∂ₓh−Gq₀)/C,
    (∂ₓh)ᵢ = SᵢGᵢq₀ᵢ.

All rates are divided by y in the φ integration. The finite enclosed log gives ζ>0. Reconstructing m=ζ(h+Δ/w) recovers the linear equations, excluding a pole of this ratio along the chosen column. In particular A=ζₒ>0 and

    R(x) = hₒ − Sₒ(Δₒ²+Gₒq₀ₒ x),    C₁=A R.
    R′(x) = (∂ₓh)ₒ − SₒGₒq₀ₒ.

The derivative bound concerns R. Multiplication by positive A preserves roots and their simplicity. It need not preserve monotonicity away from the roots. The derivative runs over one interval covering 0≤x≤1. Two additional point trajectories per model certify opposite endpoint signs in each small bracket. A simple root of R at x>0 is also simple in r. The x=0 endpoint is used only for mathematical continuation of the finite-mode system.

## Enclosures and checks

The two profile crossings are enclosed by sign changes of exp(−√200 φ)+exp(√50 φ)−2.2 within ±10⁻³⁹ of the printed centers in the code. Strict convexity and the negative value at zero give exactly two. At the bounce H=φ=0 choose the larger positive kinetic solution of 15X²−0.1X−10⁻⁸+3s²=0. The homogeneous Euler equations in [action.py](action.py) imply the rate equations in [certify.py](certify.py). The Friedmann residual obeys Ė=−3HE. Checking that computed enclosures include zero is a consistency check in addition to this exact identity.

Two point seeds on opposite sides of the 1% target are tested at entry. A third calculation covers the entire seed interval while enclosing the trajectory. Continuity gives existence of at least one calibrated seed. The conclusion holds for every such seed in this interval. It does not require uniqueness of the background shooting solution.

Each step uses ball arithmetic at 256 bits. For clock hull T, signed step b and candidate box U require the initial enclosure plus hull(0,b) f(T,U) strictly inside U. On the positive y,s,C domain the system is analytic, so the first-exit argument encloses each trajectory. The endpoint uses the degree-19 Taylor polynomial and an interval for the order-20 coefficient throughout that box times b²⁰. Coefficients are generated recursively from the ODE, dividing coefficient j of the rate by j+1. Step rejection only controls enclosure size. At the return to φ=0, reuse the prescribed bounce background enclosure for H,y,s. Keep all transported quantities including q₀. This removes interval widening without changing the exact solution. On any accepted box containing a possible D zero the derivative dD/dφ is strictly positive. Opposite endpoint signs then imply exactly one crossing.

An initial direct round trip lost enclosure near exit. A wider seed interval subsequently left the narrow sign tests unresolved. The final calculation tightens the seed calibration and explicitly bounds ζ and the gain. A failed enclosure has no physical interpretation. Reproduction with another validated integrator would test the implementation independently.

## A physical change of slicing

Use the two local constant-X surfaces passing through the same background entry and exit events, separately. X=y²/2 on the background. On field slices δX=−y²α. Let T be the displacement in proper time to the local kinetic surface. The uniform-X condition is

    −y²α + y ẏ T = 0,     T = yα/ẏ.

The interval test excludes ẏ=0 at each endpoint. It does not require a globally monotonic X. In fact the direct check gives opposite signs of ẏ at the endpoints. Propagation continues in the regular field coordinate, and the new endpoint functionals are evaluated on the original solution.

For the coordinate pullback t_old = t_new + T cos(kz) to first order, the lapse amplitude changes by Ṫ and the shift divergence by +qT. The transverse metric exponent changes by pT and the longitudinal one by ℓT. In the trace, the terms proportional to Ṫ cancel. Thus the trace of the extrinsic curvature **normal to the new surface** has perturbation

    δK_X = δK_φ + (3 Ḣ − q) T.

The term −qT matters. Simply evaluating the old scalar at the displaced time would omit the tilt of the normal. [action.py](action.py) checks the lapse, shift and trace by pulling back the metric and transforming X. No extra spatial gauge condition is needed for the trace because its background is homogeneous.

For the kinetic test alone replace the endpoint τ by

    τ_X = [3b/2 − (3 Ḣ − q₀ x)y/ẏ]/C,
    ∂ₓτ_X = q₀ y/(C ẏ),
    ∂ₓS_X = (∂ₓτ_X)/[w(1+τ_X D)²].

Use this S at both endpoints and differentiate the whole product S(Δ²+Gq₀ x) when initializing the sensitivity and subtracting the final term in R′. The bulk rates and the unit determinant are unchanged. The normalization W must be evaluated for the selected clock. These are distinct physical questions about the same background. Their respective roots can differ even though each is invariant under reparameterization of the canonical momentum.

The direct check [compare.py](compare.py) instead adds the changes of all three expansion rates and the shift and lapse to the bare ADM trace. It checks the opposite clock at each candidate zero, and tests an intentionally inconsistent relabeling of the momentum as a negative control.
