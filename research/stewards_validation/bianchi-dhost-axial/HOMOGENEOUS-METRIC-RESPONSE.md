# Homogeneous metric response to a standing tensor wave

The sourced homogeneous volume and shape on the cubic Case 1 DHOST branch with 1% incoming shear evolve regularly through the axial constraint crossing. For the largest tested mode, $K_\mathrm{in}/|H_\mathrm{in}|=0.5$, the outgoing log-volume and log axial-to-transverse scale-ratio changes are $9.3763\times10^{-10}$ and $1.5413\times10^{-10}$ per squared incoming tensor amplitude. The previous shape-momentum impulse is reproduced by the coupled flow. [Homogeneous contact and shape source](HOMOGENEOUS-TENSOR-CONTACT.md)

![Sourced volume, axial-to-transverse scale ratio and homogeneous lapse for the largest tested mode](homogeneous-metric-response.png)

The dashed line marks the nonzero-wavenumber constraint zero $D=0$. Curves use unit incoming tensor coordinate amplitude as a perturbative basis. Multiply the displayed responses by the square of the physical incoming amplitude. The background clock is uniform-field time, and the axial interval has fixed periodic identifications.

## Forced homogeneous Hamiltonian

Use $w=2\zeta_0+\eta_0$ for log volume and $e=\eta_0$ for the shape coordinate at fixed volume. Their full conjugate momenta are $R_w=P_{\zeta_0}/2$ and $R_e=P_{\eta_0}-P_{\zeta_0}/2$. Write $r_0=M(p,\ell)^\mathsf{T}+\boldsymbol b$ for the background momentum density in the $(\zeta_0,\eta_0)$ basis, with $M,\boldsymbol b$ and $h_0(N,r)$ as in the [contact calculation](HOMOGENEOUS-TENSOR-CONTACT.md). With $a=\delta R_w/\mathcal V$, $d=\delta R_e/\mathcal V$, and $J=\begin{pmatrix}2&0\\1&1\end{pmatrix}$, the first-order change in the physical momentum density is $j=J(a,d)^\mathsf{T}-r_0w$.

Expand $e^w h_0(N,e^{-w}(r_0+J(a,d)^\mathsf{T}))$ at fixed canonical momenta. After subtracting the background flow, the homogeneous quadratic Hamiltonian and tensor forcing are
$$
\frac{H_{\mathrm{hom},2}+H_{\mathrm{source}}}{\mathcal V}
=\frac12 j^\mathsf{T}M^{-1}j+\frac12 m w^2
+\alpha_0(W^\mathsf{T}j+S)-C\alpha_0^2+(FQ-T)w-2FQe .
$$
Here $m=h_0-r_0^\mathsf{T}(p,\ell)^\mathsf{T}$, $W=(p-b/2,\ell-b/2)^\mathsf{T}$, and $S=T+GQ$. $T=\langle\dot t^2\rangle$ and $Q=a_\parallel^{-2}\langle (t')^2\rangle$ are evaluated on the linear standing wave. Eliminating $\alpha_0$ gives
$$
\alpha_0=\frac{W^\mathsf{T}j+S}{2C},\qquad
L=M^{-1}j+W\alpha_0 .
$$
The forced equations in the background proper time are then
$$
(\dot w,\dot e)^\mathsf{T}=J^\mathsf{T}L,\qquad
\delta\dot R_w=\mathcal V(r_0^\mathsf{T}L-mw+T-FQ),\qquad
\delta\dot R_e=2\mathcal VFQ .
$$
When integrating momentum densities $a,d$, differentiate the background volume as well. All four dynamical variables are retained. Spatial Fourier modes generated at nonzero second-order wavenumber contribute to a separate response and do not enter this zero-mode projection at order $t^2$. [Case 1 ADM action](https://arxiv.org/html/2002.08269v2#S3.SS1)

## Standing-wave response

Evolve one cosine wave between the internal contracting and expanding $g=1$ slices. The incoming tensor coordinate is one, its canonical momentum is zero, and all four incoming homogeneous coordinate and canonical-momentum perturbations are zero. The lapse is constrained on the incoming slice. This specifies a basis response with no incoming free homogeneous perturbation.

| $K_\mathrm{in}/|H_\mathrm{in}|$ | Outgoing log volume $w$ | Outgoing $\ln(a_\parallel/a_\perp)$ perturbation |
| ---: | ---: | ---: |
| 0.05 | $9.3763\times10^{-12}$ | $1.5413\times10^{-12}$ |
| 0.10 | $3.7505\times10^{-11}$ | $6.1652\times10^{-12}$ |
| 0.25 | $2.3441\times10^{-10}$ | $3.8532\times10^{-11}$ |
| 0.50 | $9.3763\times10^{-10}$ | $1.5413\times10^{-10}$ |

For the 0.50 mode the homogeneous lapse changes the elapsed proper time between the fixed field slices by $9.3146\times10^{-6}$ in reduced Planck units per squared incoming amplitude. The background duration is $1.2001386$. These values characterize this branch and basis input. They do not select a physical vacuum or describe a scattering cross section.

DOP853 and Radau agree on the log-volume and log-scale-ratio curves within $2.8\times10^{-21}$. The previous independently integrated shape impulse matches within $1.8\times10^{-17}$ when divided by $\mathcal V_\mathrm{in}|H_\mathrm{in}|$. Ten high-precision directional derivatives of the exact lapse-constrained Hamilton equations check the forced linearization across the crossing and at both endpoints. The largest scaled flow residual was $1.8\times10^{-10}$. Clock derivatives of metric coordinates were scaled by $|H_\mathrm{in}|$ and derivatives of momentum densities by $|H_\mathrm{in}|^2$. The raw numerical background lapse residual was subtracted as an affine lapse term in the derivative replay. [Numerical records](homogeneous-metric-response.json)

A physical exchange calculation needs growing and decaying homogeneous solutions, a boundary or Green function prescription appropriate to the amplitude, and the nonzero exchanged-momentum and contact terms. The present retarded response between finite clock slices supplies one time-domain check. [Anisotropic unitarity comparison](https://arxiv.org/abs/2505.07794)

## Reproduce

Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2. The numeric calculations used the Pro CPU. An independent Codex/Astra pass checked the constrained volume-shape equations and momentum conventions.

    OPENBLAS_NUM_THREADS=1 python -B homogeneous_metric_response.py > homogeneous-metric-replay.json
    cmp homogeneous-metric-response.json homogeneous-metric-replay.json
    python -B plot_homogeneous_metric_response.py
