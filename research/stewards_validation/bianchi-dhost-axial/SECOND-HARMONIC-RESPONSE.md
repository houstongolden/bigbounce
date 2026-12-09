# Scalar second harmonic sourced by an axial standing tensor wave

An axial standing tensor wave on the cubic Case 1 DHOST branch sources a scalar mode at twice its comoving wavenumber. The scalar curvature, lapse and shift divergence remain finite through the axial constraint zero. For incoming tensor $K/|H|=0.5$, the second-harmonic curvature coefficient is $+1.4897\times10^{-10}$ at the crossing and $-2.6117\times10^{-10}$ at the outgoing internal slice, per squared incoming tensor amplitude. [Earlier homogeneous response](HOMOGENEOUS-METRIC-RESPONSE.md)

![Scalar response and the two auxiliary quartic contributions for the largest tested standing wave](second-harmonic-response.png)

The dotted line marks the zero of $D=H_\perp-\gamma\dot\phi^3/2$. The lower panel compares the quartic contributions due to the homogeneous lapse and due to the lapse and shift at $2k$. Values are in reduced Planck units and use unit incoming tensor coordinate amplitude. The upper response scales with the squared physical amplitude, and the lower contributions scale with its fourth power.

## Mixed source and constrained response

Write $t=A\cos(kz)$, $v=\dot A\cos(kz)$ at linear order, and $K=k/a_\parallel$. Keep the standing-wave scalar sector $\zeta=Z\cos(2kz)$, $\alpha=\alpha_2\cos(2kz)$ and $n=\xi_2\sin(2kz)/(2k)$. Use the same uniform-field gauge and canonical endpoint convention as the [axial cubic calculation](AXIAL-CUBIC-INTERACTIONS.md). Let $q=4K^2$, $u=\mathsf P/\mathcal V$, and take $\mathsf P$ to be the scalar mode's canonical momentum after spatial averaging. Here the factor $2\langle\cos^2(2kz)\rangle=1$ makes this $\mathsf P$ equal to the half-momentum convention in the previous single-coefficient action.

The signed spatial average of the mixed Hamiltonian is $\langle H_3\rangle/\mathcal V=h_Z Z+h_\alpha\alpha_2+h_\xi\xi_2$, with
$$
h_Z=-\frac{\dot A^2+F K^2 A^2}{2},\qquad
h_\alpha=\frac{\dot A^2-G K^2 A^2}{4},\qquad
h_\xi=-\frac{\dot A A}{4}.
$$
The negative shift term follows from $t'=-kA\sin(kz)$. With $B,\Delta,C,J$ defined as in the [regular transfer](REGULAR-TRANSFER.md) and evaluated at $q=4K^2$, the forced equations at fixed scalar canonical momentum are
$$
\begin{aligned}
m &= h_\alpha+(D-B)h_\xi,\\
\alpha_2 &= (Du-JZ+m)/C,\\
\dot Z &= \Delta Z+D\alpha_2+h_\xi,\\
\xi_2 &= u+\dot Z-B\alpha_2,\\
\dot{\mathsf P}/\mathcal V &= FqZ+Gq\alpha_2-\Delta\xi_2-h_Z .
\end{aligned}
$$
They retain the scalar dynamics at $2k$ and require no inverse of $D$. At $D=0$, the velocity still includes the tensor shift source $h_\xi$. The exact background and tensor normalization use the [Case 1 ADM action](https://arxiv.org/html/2002.08269v2#S3.SS1).

## Quartic contribution from the second-harmonic constraints

In the spatially averaged canonical action the auxiliary Hessian in $(\alpha_2,\xi_2)$ has entries
$$
-\begin{pmatrix}
B^2+\Sigma & B-D\\
B-D & 1
\end{pmatrix}
$$
in units of $\mathcal V$. Its determinant is $C=\Sigma+2BD-D^2$. Completing the quadratic at fixed scalar and tensor canonical coordinates gives
$$
\frac{\langle\Delta H_{4,2k}\rangle}{\mathcal V}
=\frac12\left(h_\xi^2+\frac{m^2}{C}\right).
$$
The homogeneous lapse is computed separately in the homogeneous gauge with both scale variables retained. At the crossing on the tested $K_\mathrm{in}/|H_\mathrm{in}|=0.50$ standing wave, the two contributions per volume are $1.8764\times10^{-18}$ at $2k$ and $3.7528\times10^{-18}$ in the homogeneous sector. This ratio is specific to this wave and slice. The contact formula holds before dynamical scalar exchange. It is a term in a constrained Hamiltonian in this coordinate convention, and an on-shell amplitude requires the exchange and the remaining contact terms. [Homogeneous lapse term](HOMOGENEOUS-TENSOR-CONTACT.md)

## Verification and scope

The four incoming fundamental tensor ratios were 0.05, 0.10, 0.25 and 0.50. Each linear standing wave starts with unit incoming coordinate and zero canonical tensor momentum, and the scalar second harmonic starts with zero canonical coordinate and momentum. Its lapse and shift are already sourced at entry. The largest-run curvature changes sign between the crossing and the outgoing slice. This is a particular forced solution and makes no assumption of an incoming adiabatic state.

Direct Fourier quadrature of the cubic source and an independent solve of the original three linear stationarity equations reproduced the reduced flow at the endpoints and on both sides of the crossing. At the crossing itself the same check solves the joint system rather than dividing by $D$. The maximum scaled difference for the auxiliary contact was $1.6\times10^{-11}$ in units of $|H_\mathrm{in}|^4$. DOP853 and Radau agreed on the curvature track within $3.5\times10^{-21}$. The comparisons use the same finite-time initial data. [Numerical records](second-harmonic-response.json)

The sourced second harmonic complements the spatially homogeneous contribution. This restricted standing wave supplies the two spatial projections driven at quadratic tensor order. A physical cutoff still needs on-shell normalization, exchange with scattering boundary conditions, off-axis channels, and the complete set of interaction terms. [Coupled angular unitarity comparison](https://arxiv.org/abs/2505.07794)

## Reproduce

Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2. The numerical runs used the Pro CPU. An independent Codex/Astra pass checked the real-mode projection, the canonical normalization, and the auxiliary Hessian.

    OPENBLAS_NUM_THREADS=1 python -B second_harmonic_response.py > second-harmonic-replay.json
    cmp second-harmonic-response.json second-harmonic-replay.json
    python -B plot_second_harmonic.py
