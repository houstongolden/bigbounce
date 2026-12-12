# Independent projection of the cubic tensor forcing

This checks a referee item for the [cubic boundary manuscript](https://github.com/houstongolden/bigbounce/pull/44) at commit 7198aeb0a22228c76333c3e62c6cb852f2b0ba1c. We derive the tensor part of the reduced action with the homogeneous and second-harmonic scalar fields held fixed. We then substitute its Fourier projection into the archived solver and compare the forced transport, including both restart cuts, the reset control, and the tuned cancellation. The two solvers share the archived background and lower-order constraint equations.

| Check | Maximum difference |
| --- | ---: |
| Unexpanded metric factors versus analytic-order projection at six sample states | 2.8 × 10⁻¹⁷ absolute |
| Analytic-order projection versus published forcing at 114,119 evaluations | 1.6 × 10⁻²² absolute |
| Direct outgoing Ricci coefficient versus archived value | 2.1 × 10⁻¹⁶ absolute |
| Outgoing Ricci coefficient after full-state restart versus archived value | 2.6 × 10⁻¹⁶ absolute |
| Outgoing reset-control coefficient versus archived value | 5.2 × 10⁻²⁰ absolute |

These are agreement checks in the paper's normalization. The largest exit-state component difference is 0.0052 times its stated mixed acceptance tolerance. The direct-to-reset ratio remains approximately 446.6 on this branch. The result checks the tensor forcing in the declared finite-time truncated model. Independent derivation of the lower-order scalar and homogeneous constraint solver, finite-amplitude accuracy, nonaxial propagation, and exterior matching remain open.

## Derivation

Start with the [ADM action](https://arxiv.org/html/2002.08269v2#S3.SS1) and the manuscript's axial metric, with transverse log warps $b+t$ and $b-t$. Write $u=kz$, $S=kN^z$, axial log perturbation $E$, local volume perturbation $W$, background volume $\mathcal V$, and proper background wavenumber $K=k/a_\parallel$. The spatial metric is diagonal. The trace of the extrinsic curvature depends on the sum of the transverse warps, so it is independent of $t$. Their extrinsic eigenvalues contain opposite tensor contributions $\pm(\dot t-St_u)/N$. The kinetic invariant therefore contributes $(\dot t-St_u)^2/N^2$ after the overall factor of one half.

For two transverse warps over proper axial distance, the intrinsic curvature scalar contains $-2(\partial_d t)^2$. The remaining terms depend on the common warp. In the axial gauge $\partial_d=K e^{-E}\partial_u$, and the intrinsic term has multiplier $F(X/N^2)/2$, with $X=\dot\phi^2/2$ evaluated at background lapse. The lapse, unitary matter terms and trace braiding supply no direct tensor dependence other than the metric factors above. The part of the spatial Lagrangian that depends on $t$ is therefore

$$
L_t=\mathcal V e^W
 \left[\frac{(\dot t-St_u)^2}{N}
 -N F(X/N^2) K^2 e^{-2E} (t_u)^2 \right].
$$

Use $p=(2\mathcal V)^{-1}\partial L_t/\partial \dot t$ to match the half-canonical convention. Legendre transformation or direct variation gives

$$
\dot t=N e^{-W}p+S t_u,\qquad
\mathcal V^{-1}\partial_t(\mathcal V p)=
\partial_u\!\left[N F(X/N^2)K^2e^{W-2E}t_u+Sp\right].
$$

Insert $N=1+\epsilon^2(\alpha_0+\alpha_2\cos2u)$, $W=\epsilon^2(w+2Z\cos2u)$, $E=\epsilon^2\eta_0$, and $S=\epsilon^2\xi_2\sin2u/2$. At linear order use $t=\epsilon A\cos u$ and $p=\epsilon v\cos u$. Extract the term of order $\epsilon^3$ by projecting the velocity onto $\cos ju$ and the flux onto $j\sin ju$, the latter by periodic integration by parts. Split the fundamental between the homogeneous and second-harmonic sectors. The homogeneous sector has no third-harmonic source. The lapse derivative of $NF(X/N^2)$ at $N=1$ is $F-2XF_X$, because the local kinetic argument varies with the lapse.

The analytic-order quadrature uses 32 equally spaced phases. A separate 65-digit calculation evaluates the unexpanded functions at 64 phases, removes the linear field, then extrapolates from $\epsilon=2^{-15}$ and half that scale. The sample set isolates shift, lapse, and scalar warp terms and includes $K=0$. The full transport replay replaces the projected source during every DOP853 and Radau right-hand-side evaluation. Both fixed archive source files and the output are pinned in the branch history. [Numerical receipt](receipt.json)

## Reproduce

From the repository root, with Python 3.12, NumPy, SciPy and mpmath:

    python -B research/stewards_validation/cubic-forcing-audit/audit.py \
      papers/cubic-boundary-response research/stewards_validation/cubic-forcing-audit/receipt.json

The reference execution took about 13 seconds on the MacBook Pro, using local CPU.
