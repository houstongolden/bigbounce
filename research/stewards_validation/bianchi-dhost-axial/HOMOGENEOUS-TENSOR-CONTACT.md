# A homogeneous tensor-pair contact and shape source in the axial DHOST branch

A pair of opposite axial tensor modes sources the spatially homogeneous lapse and the shape of the homogeneous spatial metric. On the cubic Case 1 branch with 1% incoming shear, the lapse produces the quartic Hamiltonian term $+\mathcal V S^2/(4C)$. In a frozen equipartition check this term vanishes at two clock slices, while the force on the homogeneous shape momentum remains nonzero. A separate time-dependent standing-wave calculation gives a positive shape impulse. These results isolate the homogeneous lapse contribution and the leading shape source. A scattering cutoff still requires the rest of the quartic Hamiltonian and exchange amplitudes. [Parent axial cubic calculation](AXIAL-CUBIC-INTERACTIONS.md)

![A zero of the homogeneous lapse source and the independent standing-wave shape impulse](homogeneous-shape-source.png)

## Homogeneous lapse at fixed canonical momenta

Keep both homogeneous log-scale perturbations $\zeta_0$ and $\eta_0$, with $a_\perp\to a_\perp e^{\zeta_0}$, $a_\parallel\to a_\parallel e^{\eta_0}$, and physical volume factor $e^{w}$ with $w=2\zeta_0+\eta_0$. The fixed-polarization tensor perturbation $t$ has nonzero axial wavenumber. Take spatial averages over a periodic axial interval with fixed identifications. The homogeneous shift enforces the global momentum constraint. The standing-wave test used below has zero net axial momentum. [Case 1 ADM formulation](https://arxiv.org/html/2002.08269v2#S3.SS1)

At the background spatial metric, let $v=\dot t$ at linear order, $T=\langle v^2\rangle$, and $Q=\langle(t')^2\rangle/a_\parallel^2$. Equivalently $T=\langle\pi_t^2\rangle/(4\mathcal V^2)$ at background lapse one with the full tensor momentum $\pi_t$. Write $F=1+f$, $G=F-2XF_X$, $p=H_\perp$, $\ell=H_\parallel$, $b=\gamma\dot\phi^3$. At fixed homogeneous momenta per background volume $r$, the lapse-dependent part of the homogeneous Hamiltonian density divided by $\mathcal V$ is
$$
h_0(N,r)=\frac{N}{2}(r-\boldsymbol b/N^3)^\mathsf{T}M^{-1}(r-\boldsymbol b/N^3)-NP(\phi,X/N^2),\qquad
M=\begin{pmatrix}-2&-2\\-2&0\end{pmatrix},\quad
\boldsymbol b=\frac b3(2,1)^\mathsf{T}.
$$
Terms independent of the lapse have no effect here. At $N=1$ and $r=M(p,\ell)^\mathsf{T}+\boldsymbol b$, the background constraint is $h_{0,N}=0$. Differentiation at fixed $r$ gives
$$
h_{0,NN}=-2C,\qquad C=(1-g)X+6\beta X^2+3Hb+\frac34b^2 .
$$
This is the same $C$ as in the nonzero-wavenumber canonical reduction. The homogeneous tensor source in the lapse equation is $S=T+GQ$, from $NT+NF(X/N^2)Q$. Expand around the background homogeneous phase-space point. The terms $-C\alpha_0^2+\alpha_0 S$ give
$$
\alpha_0=\frac{S}{2C},\qquad
\frac{\Delta H_{4,\mathrm{lapse}}}{\mathcal V}=\frac{S^2}{4C}.
$$
This is the homogeneous lapse term in a spatially averaged Hamiltonian. It does not eliminate either of the two homogeneous metric pairs or include the lapse and shift at nonzero exchanged momentum.

## Independent shape forcing

At fixed canonical tensor momentum and amplitude, the tensor Hamiltonian at displaced homogeneous scales contains $e^{-w} NT+e^{w-2\eta_0} NFQ$, normalized by the undisplaced background volume. Vary the shape coordinate $e=\eta_0$ at fixed $w$. The homogeneous lapse solution depends on $w$ and the homogeneous momenta, and its derivative along this fixed-volume shape direction vanishes. The conjugate momentum is $P_e=P_{\eta_0}-P_{\zeta_0}/2$, using full canonical momenta. The tensor gradient adds the leading force
$$
\dot P_e\big|_{\mathrm{tensor}}=2\mathcal V FQ .
$$
The homogeneous background Hamiltonian is independent of this fixed-volume shape coordinate. A fixed periodic identification makes the relative box shape meaningful. The formula also identifies the traceless stress that would enter the homogeneous evolution.

For a frozen harmonic equipartition test, $T=FQ$ yields $S/Q=F+G=2-4f$. The reconstructed branch reaches $f=1/2$ at $\phi=-0.001389124777$ and $0.069691957487$. At both roots the contact vanishes while the shape force is $3\mathcal VQ$. This is a frozen phase-space diagnostic. The earlier initial-state audit found no controlled internal adiabatic preparation for the studied long wavelengths. [Initial-state audit](CUTOFF-AND-MATCHING.md)

## Time-dependent check

Evolve one standing wave $t=A(t_\mathrm{clock})\cos(kz)$ between the two internal $g=1$ surfaces. To avoid imposing an adiabatic state, choose unit incoming coordinate amplitude and zero incoming tensor momentum as a basis input. The physical impulse for a small incoming amplitude $\varepsilon$ scales as $\varepsilon^2$. The mode equation $d(\mathcal V\dot A)/dt_\mathrm{clock}=-\mathcal V F K^2 A$ gives
$$
\Delta P_e=\int \mathcal V F K^2 A^2\,dt_\mathrm{clock}
=-[A\,\mathcal V\dot A]+\int \mathcal V\dot A^2\,dt_\mathrm{clock}.
$$
Dividing by $\mathcal V_\mathrm{in}|H_\mathrm{in}|$, the impulse rises from $9.55605\times10^{-8}$ to $9.55605\times10^{-6}$ across incoming $K/|H|$ from 0.05 to 0.50. DOP853 and Radau agreed on this scaled impulse within $2.9\times10^{-17}$. An independent integration-by-parts evaluation agreed within $3.4\times10^{-21}$. This calculation yields a momentum response for the stated standing wave. Its full metric response requires the remaining homogeneous evolution and boundary conditions.

Twenty high-precision exact lapse solves reproduced the quartic coefficient after subtraction of the background and quadratic pieces. The largest absolute contact-coefficient discrepancy, scaled by $C$, was $3.2\times10^{-14}$. The raw numerical background lapse residual was removed as a linear term before this derivative check, leaving its Hessian unchanged. At $D=0$, $C=7.76027917\times10^{-4}$ on the branch. The selected finite-wave contact term remains regular there. [Numerical receipt](homogeneous-tensor-contact.json)

## Reproduce

Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2. Execution used the Pro CPU. Independent Codex/Astra passes checked the lapse Hessian, contact sign, and shape-force interpretation.

    OPENBLAS_NUM_THREADS=1 python -B homogeneous_tensor_contact.py > homogeneous-replay.json
    cmp homogeneous-tensor-contact.json homogeneous-replay.json
    python -B plot_homogeneous_tensor_contact.py
