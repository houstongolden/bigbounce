# Local entropy-acceleration test on the two-rolling-field fiducial solution

The printed mixed mass gives a dimensionless residual **−0.38491922** for a transverse field displacement on the low-density expanding slice. Changing only the mixed quartic coefficient to −18 gives **−4.9×10⁻¹⁶**. The two conventions both pass the independent pure-velocity seed at this instant. This tests a specific necessary condition for a regular long-wavelength matching, before any propagation comparison. [Frozen protocol](PROTOCOL.md) · [Actual values](result.json) · [FPV background and perturbation equations](https://arxiv.org/html/2509.06148v1#S3).

**Data on the slice.** Evolve from the released fiducial bounce to t=3,635,240 unreduced Planck times. In these units H=1.1376216×10⁻⁷, a=283.89629 and ρ/ρc=3.77×10⁻¹⁵. Write v for the proper field velocity vector, e=v/|v| and n=(-e₂,e₁). For a displacement d=n set δv=−e(∇V·d)/|v|. For a velocity seed take d=0, δv=Hn (unit transverse field per e-fold). In both cases δρ=0, v·d=0. Multiplying by a Fourier profile gives zero initial scalar momentum density to linear order. A flat initial three-metric with unperturbed extrinsic curvature therefore solves the **classical** linear Hamiltonian and momentum constraints for any k on this slice; quadratic gradient energy is outside this linear test. Fix the initial proper-time chart with unperturbed lapse and shift. The common scale and expansion are consistent with the effective homogeneous Friedmann equation. This construction introduces no condition at H=0.

**What must match.** In Eq. 24 the difference between the field variation and Q points along v. Write Q=δφ+vC. For these metric data C and its first derivative vanish initially; an unknown second derivative contributes only v times a scalar and drops out after projection. Thus the signed initial residual of Eqs. 25–26, evaluated on a homogeneous Jacobi column, is
$$
D(K)=n^T[\delta\ddot\phi+3H\delta v+M d]/H^2+K^2 n^Td,
\qquad K=k/(aH).
$$
Here M is the cosmic-time dressed mass, and the acceleration is an inertial field-coordinate acceleration projected on the instantaneous normal. Differentiating the moving-basis entropy scalar twice also produces normal-derivative terms; these cancel between the two sides because their initial fields and velocities match. The homogeneous variation gives δφ̈=−3Hδv−V''d since δH=0. Common mixed-gradient terms in the mass are proportional to v⊗∇V+∇V⊗v and vanish between normals. For mixed magnitude c=9 or 18 the surviving intercept for the displacement seed is
$$
D(0)=2(18-c)\left[4\pi G\gamma\lambda/(3\sin\lambda b)\right]^2
 |v|^2 v_1 v_2 n_1 n_2/H^2 .
$$
The direct 2×2 evaluation agrees within 10⁻¹⁵ with this scalar contraction. The [classical mixed-term derivation](../fpv-field-rotation/) motivates the second convention; it does not determine all bounce corrections.

At K=1/128 the printed residual is −0.38485818 and the modified residual is +0.00006103516. The K² change is the explicit gradient term **evaluated on homogeneous data**. It is not a measured finite-k trajectory. Central differences of exact equal-density nonlinear patch accelerations verify the displacement-column input within 4.3×10⁻⁹ H²; the velocity-column error is below 2.5×10⁻¹² H². Run `python3 check.py` with NumPy and SciPy.

**Interpretation.** The nonzero low-density intercept excludes this regular classical-limit identification for the printed mass on the specified fiducial slice. Passing the transverse test leaves longitudinal acceleration, propagation and dressed constraints open. FPV Eqs. 24–30 give the variable, reduced evolution and inverse-momentum prescription. They do not derive an effective finite-k lapse and shift identification for a family of homogeneous patches through the bounce. We therefore report a local condition rather than infer a full through-bounce transfer. An alternative embedding would have to derive nonvanishing initial metric or shear corrections and demonstrate their classical limit.

The requested native referee suggested testing a regular constrained family and distinguishing an O(k²) discrepancy from a finite intercept. The signed-in Grok Bot desktop displayed “You Bot (you.md)” and disclosed no underlying model. It supplied a text suggestion and did not run or inspect these numerical results.
