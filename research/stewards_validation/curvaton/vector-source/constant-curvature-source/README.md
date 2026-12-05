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
