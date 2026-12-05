# Two-wave check of the constant-curvature vector source

Zhu & Chen v3 give a constant-curvature-gauge scalar source in real space (Eq. 114), its transverse divergence (Eq. 113), and a final convolution (Eq. 118). Evaluate these at one conformal time with positive constant sound speed, the dust-contraction scalar constraint of Eq. 100 and a real scalar field. Write q=k−p, D=1/p²+1/q², u=e·p for a unit transverse polarization e, and d=p·q. In the following coefficients suppress the common i ζp ζq/k² factor.

* In the **ordered** p,q term, the gradient product gives −(21/4) p_b q_a. Multiplying the two Hessians uses E_p=3ζ_p/(2 c_s² p²). The Laplacian contributes a minus sign; the explicit minus sign before the Hessian terms in Eq. 114 reverses it. The combined transverse contraction is u(k·q)[−21/4+9dD/(4c_s²)]. This agrees with using Eq. 115 directly.
* Equation 118 as printed gives u(k·p)[21/4+9(k²+p²)D/(4c_s²)], with x=|q|/k and y=|p|/k. Ordered convolution kernels need only agree after summing the two orderings, since the scalar product is symmetric.
* For a distinct **unordered** pair sum both orders once. The real-space coefficient becomes u(p²−q²)[21/4−9dD/(4c_s²)]. Subtracting this from the printed pair sum leaves u(p²−q²)9k²D/(2c_s²). Thus equal-length pairs cancel for both sources, even when their individual ordered contributions differ. Other zeros include a transverse polarization with e·p=0. For nonzero k and nonzero unequal lengths the pair generally differs; cancellations between different pairs are possible in a larger field. No zero-mode inverse Laplacian enters this test.

**Real-space numerical check.** On the periodic cube [0,2π)³ take ζ=cos(p·x)+cos(q·x), p=(1,2,0), c_s=1. Each positive-wave coefficient is 1/2. Choose e along p projected perpendicular to k. Differentiate spectrally, form the explicit three-dimensional products of real fields at each site, FFT the nine tensor components and contract independently. The chosen frequencies and their products are resolved even at 16³. Values below are imaginary parts of the positive-k Fourier coefficient in cube-volume-average normalization.

| q | Lattice Eq. 114 → 113 | Analytic pair from Eq. 114 | Printed Eq. 118 pair |
|---|---:|---:|---:|
| (2,0,1), equal lengths | zero within 10⁻¹⁵ | 0 | 0 |
| (2,1,1), unequal lengths | −0.0220246104841 | −0.0220246104841 | −0.376112579037 |

The same test passed at 16³ and 32³. It distinguishes the instantaneous transverse source on a fixed slice. It does not evolve vacuum mode functions, integrate a vector spectrum or energy, or adjudicate the published backreaction or no-go conclusion. The paper's published results remain the reference for its reported spectra.

[Zhu & Chen v3, Eqs. 100 and 113–118](https://arxiv.org/html/2409.09458v3#S4.SS4) · [Both orderings and resolutions](results.json) · [NumPy replay](check.py).

## Integrating the instantaneous source

Hold fixed the paper's separable Eq. 87 scalar transfer, Gaussian scalar statistics, a rectangular scalar spectrum of height 2.1×10⁻⁹ on [kmax/g,kmax] on **both** scalar legs, zero initial induced-vector amplitude and the finite matter-contraction interval. Here r=k/kmax and c_s kmax |τ₀|=2. These choices define a comparison of three dimensionless per-polarization vector powers. At g=10⁴ the results are:

| c_s | r | Eq. 81 doubled direct, printed 118 | Both Wick terms, printed 118 | Both Wick terms, source 114 |
|---:|---:|---:|---:|---:|
|1|0.1|1.58012×10⁻¹²|7.90057×10⁻¹³|7.14890×10⁻¹⁸|
|1|0.3|7.51298×10⁻¹¹|3.75649×10⁻¹¹|1.47055×10⁻¹⁷|
|1|1|1.48020×10⁻⁹|7.40043×10⁻¹⁰|5.23979×10⁻¹⁸|
|0.1|0.1|1.58006×10⁻⁶|7.90027×10⁻⁷|1.85678×10⁻¹²|
|0.1|0.3|7.51295×10⁻⁵|3.75647×10⁻⁵|5.16020×10⁻¹²|
|0.1|1|1.48020×10⁻³|7.40043×10⁻⁴|5.14722×10⁻¹²|

**Convolution and normalization.** Integrate the half-domain y≤x of the triangle with x=q/k, y=p/k. Set a=(1+y²−x²)/2, D=x⁻²+y⁻² and d=(1−x²−y²)/2. The measure after removing the squared parallel factor from Eq. 81 is dx dy (y²−a²)/(xy)². Let A=a[21/4+9(1+y²)D/(4c_s²)], B=−(1−a)[21/4+9(1+x²)D/(4c_s²)], and C=(1−2a)[−21/4+9dD/(4c_s²)]. In the table's column order the remaining factors are A²+B², (A+B)²/2 and C²/2. The halves convert the squared unordered-pair coefficient to the paper's doubled-direct normalization. All three are multiplied by the same scalar power squared and time factor squared.

The latter amplitude, up to a common phase, is (2r/c_s) times the integral of exp[2ir(x+y)u]/u² from u=1 to g, with u=τ/τ₀. We evaluate it by sine/cosine integrals and independently check oscillatory quadrature. We do not use the phase as printed in Eq. 119 since Eq. 87 assigns a phase to each scalar leg. All 12 cases including g=32 and 1024 are recorded. The largest fractional change from 192 to 384 Gauss nodes per coordinate was 1.46×10⁻⁹. At r=1, c_s=1 the Eq. 114 power rises from 1.27×10⁻¹⁸ at g=32 to 5.24×10⁻¹⁸ at 10⁴, while doubled-direct Eq. 118 rises from 1.38×10⁻¹⁴ to 1.48×10⁻⁹. In the squeezed region d vanishes with the smaller leg and suppresses the strongest inverse-power term. These finite samples do not determine an asymptotic power law.

This is a spectrum at specified wavenumbers, not a fitted normalization or integrated energy-density bound. Eq. 87 retains a growing-mode approximation even at early times when the band contains subhorizon modes. The calculation does not test a replacement transfer history, other gauges, the bounce or the paper's full instability conclusion.

[Finite-start spectra and convergence](integrated-results.json) · [Integration code](integrate.py) · [Paper Eqs. 81–87 and 113–120](https://arxiv.org/html/2409.09458v3).

## Integrated energy and perturbative threshold

Equation 131 gives δV = ∫r P_G(r) dr /(6 c_s²) for r=k/kmax. Two scalar legs each in [1/g,1] can sum to external r arbitrarily near zero or as high as 2. For g=10⁴ and the same scalar transfer and amplitude, the dimensionless ratios are:

| c_s | r interval | Printed doubled-direct | Printed both Wick terms | Eq. 114 both terms |
|---:|---|---:|---:|---:|
| 1 | (0,1) | 1.01611×10⁻¹⁰ | 5.08054×10⁻¹¹ | 1.23293×10⁻¹⁸ |
| 1 | (1,2) | 1.84943×10⁻¹⁴ | 9.24102×10⁻¹⁵ | 1.74768×10⁻²⁰ |
| 1 | Full | 1.01629×10⁻¹⁰ | 5.08146×10⁻¹¹ | **1.25041×10⁻¹⁸** |
| 0.002 | (0,1) | 3.96917×10¹¹ | 1.98458×10¹¹ | 2759.71 |
| 0.002 | (1,2) | 7.22313×10⁷ | 3.60949×10⁷ | 63.3772 |
| 0.002 | Full | 3.96989×10¹¹ | 1.98494×10¹¹ | **2823.09** |

Table 1 reports 6.8×10⁻¹¹ and 2.7×10¹¹, respectively, from a fitted power law at r<1 via Eqs. 121–122. Our printed doubled-direct integrals over **that same interval** are 1.49 and 1.47 times the reported rounded values. Extending beyond 1 adds about 0.018% to the doubled-direct total. A fit is not an exact spectral integral, and this comparison does not isolate the full cause of the numerical difference.

**Integration checks.** We integrate in ordered scalar lengths v=p/kmax≤w=q/kmax and R=r² between (w−v)² and (w+v)², splitting at R=1. The phase frequency is 2(v+w), independent of R. The variable change absorbs the soft-region cancellation via the triangle factor [(w+v)²−R][R−(w−v)²]/(4v²w²). There is no external infrared cutoff; the exactly equal-leg diagonal has zero measure. Refinement from 128 to 192 nodes in each scalar coordinate at 80 R nodes changed each integral by <3.4×10⁻¹⁰ fractionally. Doubling R nodes from 40 to 80 at 128 scalar nodes changed results by <1.1×10⁻¹⁴. Reversing the integration order, integrating r down to zero and directly squaring each kernel at c_s=1, 0.1 and 0.002 agrees within 1.5×10⁻⁹. The two codes share the time primitive and assumptions.

At fixed g and dimensionless scalar band, Eq. 114 gives exactly δV=C₄/c_s⁴+C₆/c_s⁶+C₈/c_s⁸ within this model, because its source is affine in 1/c_s², the time amplitude scales as 1/c_s and Eq. 131 contributes another 1/c_s². The full-domain coefficients are (2.8370650, 2.4399586, 7.2270939)×10⁻¹⁹. Their unique positive unit-energy threshold is **c_s=0.00539971697**, where direct numerical squaring yields 1.00000000063. The [separate uniform-field benchmark](../mode-exchange/energy.json) reports 0.00162014 under its own source approximation. A formal prediction above unity flags breakdown of perturbative self-consistency. It cannot give the ensuing nonlinear energy density or establish a general bounce exclusion.

[Integrated coefficients, split domains and refinements](energy-results.json) · [Radial-first checks and threshold](energy-crosscheck.json) · [Scalar-leg-first code](energy.py) · [Radial-first code](energy_crosscheck.py) · [Zhu & Chen Eqs. 121–122 and 130–133](https://arxiv.org/html/2409.09458v3).
