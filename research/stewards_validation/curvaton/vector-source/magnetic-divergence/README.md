# Observer-frame magnetic curvature on a matter-contraction slice

Which of the two very different gauge-dependent energy estimates describes what a comoving observer measures? We can now calculate a different, covariantly defined curvature observable on a specified slice. It is the variance of the helicity-one contraction of the magnetic Weyl tensor measured by the normal to the scalar field. A single perfect fluid with timelike scalar gradient has zero energy flux, anisotropic stress and vorticity in this frame. The magnetic Weyl vanishes in the background and for first-order scalar perturbations. The result probes the order-two curvature. A heuristic energy assigned to the metric shift and a local curvature norm have different physical definitions.

![Normalized magnetic curvature in the finite Gaussian band at sound speed 0.002](magnetic-band.png)

**Independent prediction.** In the perfect-fluid magnetic-divergence constraint, the source on this slice is the commutator of the first-order shear and electric Weyl. Its sign depends on dual orientation, and drops out of the norm. The two-wave test's predicted normalized helicity-one power was 0.0377278741643. Independently solving the transverse ADM momentum constraint and evaluating the resulting four-dimensional curvature gave 0.0377278741837, an absolute difference of 1.94×10⁻¹¹. Omitting the induced shift in that same geometry gave 0.1598927004. The reduction includes interference between the shift and the scalar geometry. This is one constrained slice; the computation supplies no retarded solution across the bounce. [Prediction frozen before readback](prediction.md) · [ADM and four-dimensional calculations](../magnetic-weyl) · [Ellis and van Elst, Eq. 46](https://arxiv.org/abs/gr-qc/9812046)

**Gaussian band.** Write ζ(x)=∫d³p ζ(p) exp(ip·x)/(2π)³ and define Pζ(p)=2π² A_s/p³ within a top-hat band [kmax/g,kmax]. Set A_s=2.1×10⁻⁹, τ=−1, a=1, H=−2 and kmax=2/c_s. These are conformal time units at the final contracting slice. Assign independent Gaussian Fourier amplitudes with the reality condition. Each mode has a common deterministic real growing branch proportional to (sin x + cos x /x)/τ² with x=−c_s pτ, normalized to its specified final amplitude. Its shift potential is β(p)=b(p)ζ(p) from Eq. 35. The other independent real solution, vacuum quadrature, any second field, higher-order matter, nonscalar initial modes and evolution beyond this slice are outside this construction. The earlier two-wave check used the full complex mode function to define a different deterministic test field.

Let V_i(k)=(δ_ij−k̂_i k̂_j)B_jl(k)k̂_l; i is summed over both transverse components. The reported quantity is ∫P_V(k)d³k/(2π)³/H⁴ in the background orthonormal frame. With p≤q, μ=phat·qhat, both Gaussian contractions give

    (A_s² / a⁴H⁴) ∫dln q ∫dln p ∫(dμ/2)
        [p⁴ q⁴ μ²(1−μ²) / (p²+q²+2pqμ)] [b(p)−b(q)]² .

The two orderings are included once on this half-domain. The selected branch is nonsingular in the finite band 0 < x ≤ 2. At small x, b(p) approaches −9/(2c_s² p²) at leading order in the chosen units. The angular average of μ²(1−μ²) is 2/15, and the remaining hard-leg logarithmic integral of q² is kmax²/2. The variance divided by H⁴ therefore grows as (27/80) A_s² c_s⁻⁶ ln g plus a bounded term for this branch. The numerical slope over g=10⁵ to 10⁶ agreed to 10⁻⁹ relative at c_s=1. Sound-speed scaling here includes the movement of the physical band edge with c_s.

| Duration ratio g | Variance / H⁴, c_s=1 | Variance / H⁴, c_s=0.002 |
|---:|---:|---:|
| 32 | 3.19254×10⁻¹⁸ | 0.04988 |
| 1,000 | 8.30569×10⁻¹⁸ | 0.12978 |
| 10,000 | 1.17328×10⁻¹⁷ | 0.18332 |
| 1,000,000 | 1.85870×10⁻¹⁷ | 0.29042 |

A separate Codex calculation on the Pro, given the field and the constraint but none of these answers, integrated in log p, log(q/p) and cosθ. Its g=32 and 10⁴ values agreed to better than 4×10⁻¹⁰ relative. At the small-sound-speed benchmark the rms transverse tidal amplitude is 0.428 H². This finite value cannot establish perturbative control of the complete Weyl tensor, scalar sector or background. A two-field observer has to be specified afresh; energy flux, anisotropic stress or relative field momentum can re-enter the Bianchi constraint. [Quadrature, refinement and frozen two-wave comparison](gaussian-slice.json) · [Executable calculation](gaussian_slice.py)

## Full positive-frequency scalar mode on the same finite band

The exact Eq. 8 positive-frequency mode has endpoint spectrum A_s(1+x²), x = c_s p |τ|. We retained this scale dependence and the complex logarithmic velocity in β. For nonzero external k, applying the quadratic observable to the vacuum leaves the two-creation part. Dagger ordering conjugates the first kernel. The two contractions give the squared magnitude of the unordered determinant, with the same half factor on the full two-leg domain. This is a connected, band-limited operator variance. The isotropic one-point mean vanishes. Removing the band or asking for a renormalized stress-energy expectation is a separate calculation.

At g = 10,000 and unit sound speed the variance/H⁴ becomes **3.78731×10⁻¹⁷**. At sound speed 0.002 it is **0.59177**, giving rms transverse tidal curvature **0.769 H²**. Keeping the complex mode velocity but flattening the endpoint scalar power gives 1.18399×10⁻¹⁷ at unit sound speed, close to the real-growing result 1.17328×10⁻¹⁷. The increasing power near the hard end accounts for most of the change. The soft logarithmic coefficient triples, to (81/80) A_s² c_s⁻⁶, because the hard-leg moment acquires the factor 1+x². The g=10⁵ to 10⁶ numerical slope agrees to 3×10⁻¹⁰ relative. A separate calculation on the Pro formed the original mode and derivative directly, without their ratio, and reproduced both the g=32 and 10,000 integrals to within 10⁻⁹ relative. These two state prescriptions share the same infrared scalar normalization. Neither includes entropy conversion or predicts a post-bounce tidal signal. [Frozen comparison](vacuum-protocol.md) · [Vacuum results, controls and refinements](vacuum-slice.json)
