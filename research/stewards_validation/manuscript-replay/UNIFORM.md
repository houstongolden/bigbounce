# A frequency-independent energy estimate through directional crossing

**Proposed lemma for independent review.** On the [calibrated cubic background](ANGLE-CERTIFICATE.md), every mode of the specified linear constrained ADM system with physical wavenumber k bounded below by a fixed positive k₀ throughout the interval admits an energy estimate with a constant independent of the wavenumber and direction. The norm includes a combination of momentum and curvature fixed by the lapse constraint. The claim does not extend to the ordinary unweighted canonical norm.

[Exact algebra](uniform_energy.py) · [Numerical stress test](uniform_probe.py) · [Recorded output](uniform-check.txt)

## 1. Which terms can grow with frequency?

Use proper time, k̇ = −ℓk, θ = 2p+ℓ and Δ = ℓ−p. The expansion in the transverse plane has diagonal entries p ± δ. Write ζ, χ for transverse curvature and plus polarization, and u,w for their half-canonical momenta per volume. The odd polarization decouples by reflection in the plane containing the symmetry axis and wavevector. On the axis either transverse basis may be used.

Let O(q) denote a smooth bounded linear form in the positions alone. Other O terms similarly specify allowed variables. Coefficients here are independent of k. The [canonical block](CANONICAL.md) gives

    C α = D u + δ w − G k² ζ + O(q)
    ζ̇ = Δ ζ − δ χ + D α
    χ̇ = w + δ α + O(q)
    u̇ = −(θ+Δ)u + F k² ζ + G k² α + O(w,α,q)
    ẇ = δ u − F k² χ + O(w,α,q).

To check completeness, partition the quadratic form into its position block, mixed block Q (seven rows by three positions) and the joint block of the earlier proof. Shift amplitudes include one factor of k. The curvature term adds only k² diag(F,−F,−F) to the position block and Gk² to the lapse–ζ entry of Q. The longitudinal shift row of Q is (−Δ,δ,0). In this row the shift advection and volume variation yield 2(p−ℓ)ζ+2δχ in the action and the braiding contributions cancel. Frame rotation multiplies positions with smooth coefficients independent of frequency magnitude.

With the lapse held explicit, only the longitudinal shift depends on u, with coefficient one. This follows from the triangular inverse. The momentum equations use Q transposed times the solved rates and auxiliaries, plus the position block times q, minus θ times the momenta. Thus the shift row determines the displayed u coefficients. The script verifies these identities with arbitrary remaining position couplings. Odd momentum and velocity obey the analogous oscillator equations with squared speed F.

## 2. An invertible change at both types of zero

Choose any fixed reference frequency μ > 0, using consistent units. Define

    L = D² + μ² G²
    X = (D k ζ + μ² G u/k)/L
    h = k χ − δ X
    a = (D u + δ w − G k² ζ)/C.

Here X denotes a perturbation variable only. The [crossing order](CANONICAL.md) excludes D = G = 0. By compactness L has a strictly positive lower bound over the time and angular domain. The inverse with R = (Ca−δw)/k is

    k ζ = D X − μ² G R/L,     u/k = G X + D R/L,     k χ = h + δ X.

Write Y = (X,h,a,w). Positions are O(|Y|/k), and α = a + O(|Y|/k). Thus |Y| is uniformly equivalent on the constraints to the Euclidean norm of (kζ,kχ,u/k,α,w) for k ≥ k₀. The forward inequality uses the constraint for a. The reverse uses the displayed inverse. This explicitly identifies the regularity being controlled.

## 3. The fast terms cancel in the energy

Let v = (X,h), r = (a,w), K = diag(C,1) and

    A = (ℓG + Ġ)D − G Ḋ − F D²
    P = [ A+(F−2G)δ²    (F−G)δ ]
        [ (F−G)δ         F     ].

Differentiating the transformation gives

    v̇ = k r + O(|Y|),       K ṙ = −k P v + O(|Y|).

In particular D u̇ and −Gk² ζ̇ cancel their order-k² lapse terms exactly. In the derivative of Ca, the coefficient of kX is

    F D² − DG(θ+2Δ) + ḊG + 2ℓGD − ĠD + (2G−F)δ²
    = −A + (2G−F)δ².

The Ḋ term survives even at D = 0. The exact script checks that after clearing the positive k-independent denominator CL², remaining explicit powers of k are zero or negative. All coefficients and required time derivatives are bounded on the compact background interval. The direction evolves with a rate depending on shear and direction only. A meridional frame with fixed azimuth suffices by axisymmetry, with its endpoint limit on the axis. This gives bounds uniform in direction. No estimate as k tends to zero is used.

Crucially, the [certified normalized gradient matrix](ANGLE.md) is exactly K^(−1/2) P K^(−1/2). Thus 0.35 K < P < 13 K in quadratic-form order. C has a positive uniform lower bound. The energy

    E = vᵀ P v + rᵀ K r

is uniformly equivalent to |Y|². Apply the same argument to real and imaginary parts of complex modes. The order-k terms in its derivative are 2k vᵀP r − 2k rᵀP v = 0. Bounded derivatives of P and K and the bounded remainder give |Ė| ≤ M E. Therefore

    E(t) ≤ exp(M |t−t₀|) E(t₀)

with M independent of frequency and angle. The proper-time interval is finite since the field speed is bounded away from zero. For the odd mode use F times the square of k times its position plus the square of its momentum per volume. The same cancellation holds. Compact time and finite positive scale factors ensure a sufficiently large comoving magnitude meets the assumed physical threshold throughout.

**Limit of the claim.** No useful size for M is established here. See the [finite-gain comparison](FINITE-GAIN.md) for numerical endpoint ratios. A frequency-independent bound can still allow enormous finite amplification. The transformation mixes derivative orders. This argument gives neither general nonlinear well-posedness nor a gauge-independent energy estimate in conventional metric data. It does not choose a physical cutoff or resolve the superluminal tensor cone.

## 4. A numerical failure worth retaining

The stress test evaluates the full instantaneous generator at entry, exit, bounce, both G zeros and the directional D zero for each of five incoming angles. These are mathematical probes in reduced units. No operational access to arbitrarily high energies is assumed. The reported quantity is the maximum infinity norm of the generator divided by k minus its leading matrix, after instantaneous diagonal balancing by sqrt(C) on X and a. It is neither gain nor a relative error in a solution.

| k | Direct binary64 | 65-digit solve with rounded input block | Same solve enforcing zero shift square |
|---:|---:|---:|---:|
| 100 | 0.457059 | 0.457059 | 0.457032 |
| 1,000 | 0.0485947 | 0.0485946 | 0.0457032 |
| 10,000 | 0.477664 | 0.293729 | 0.00457032 |

The longitudinal shift has no self-square in the exact action. The frozen matrix assembly leaves a coefficient as large as 1.11 × 10⁻¹⁶ in magnitude. In the two extended-precision columns only this entry changes. Both start with the binary64 zero-gradient block and restore the curvature terms in extended precision. Background coefficients remain binary64. The derivative of C uses a centered difference. This comparison diagnoses sensitivity to assembly errors. The energy proof is algebraic.

For replay use the [pinned angle-source extraction](ANGLE.md) and Python with SymPy, mpmath, NumPy and SciPy. Last digits depend on the numerical libraries.

    python -B uniform_energy.py
    OPENBLAS_NUM_THREADS=1 python -B uniform_probe.py angle-source

Claude Sonnet 5.5 checked the leading cancellation in the initial μ = 1 formulation. Its concerns motivated the explicit mixed-block derivation, full matrix positivity check and scope restrictions. The generalized calculation and probe still require independent review. Related work includes [Ijjas on gauge choice during crossing](https://arxiv.org/abs/1710.05990) and [Kovács and Reall on well-posed formulations](https://arxiv.org/abs/2003.08398). These address different settings. Priority is unresolved.
