# Independent lower-order constraints for the cubic transport

This audit reproduces the lower-order homogeneous and $2k$ responses entering [Cubic Boundary Response](https://github.com/houstongolden/bigbounce/pull/44) at commit 7198aeb0a22228c76333c3e62c6cb852f2b0ba1c. It derives both quadratic actions from the [axial restriction of the Case 1 ADM action](https://arxiv.org/html/2002.08269v2#S3.SS1), solves their stationarity systems, and independently projects the tensor source. The replay also substitutes the separately derived [cubic tensor flow](../cubic-forcing-audit/README.md). It shares the archived homogeneous background trajectory, initial preparation, time integration algorithms and curvature readout.

| Compared with the archived transport | Maximum absolute change |
| --- | ---: |
| Direct outgoing curvature coefficient | 5.0 × 10⁻¹⁸ |
| Outgoing curvature coefficient after either full-state restart | 6.3 × 10⁻¹⁷ |
| Outgoing curvature coefficient after the reset | 1.7 × 10⁻²⁰ |

All 14 exit-state components were inside the stated mixed restart tolerance. The largest component discrepancy was 0.427 times that tolerance. The independent run retained the direct and reset coefficients near $1.95289224817\times10^{-3}$ and $4.37299241477\times10^{-6}$, respectively. The ratio remains about 446.6 for the declared incoming-state comparison.

## Derivation and normalization

Use background transverse and axial rates $p,\ell$, background volume $\mathcal V$, $b=\gamma\dot\phi^3$, background kinetic argument $X=\dot\phi^2/2$, and common scalar warp $\zeta$. The quadratic action follows from expanding the exact reduced density. If $a=p+\dot\zeta-N^z\partial_z\zeta$ and $c=\ell+\dot E-\partial_z N^z$ are the two common extrinsic curvature numerators, the scalar density per background volume is

$$
e^{2\zeta+E}\left[
 \frac{-a^2-2ac}{N}+\frac{b(2a+c)}{3N^3}
 +N P(X/N^2,\phi) +\frac{N F(X/N^2)}2 R^{(3)}
\right].
$$

For the $2k$ projection set $E=0$, $\zeta=Z\cos2u$, $N=1+\alpha\cos2u$ and $kN^z=\xi\sin2u/2$. Here $u=kz$ and $q=4(k/a_\parallel)^2$. First expand the entire density, retaining the quadratic shift advection in $a$. Averaging introduces $\langle\cos^2 2u\rangle=\langle\sin^2 2u\rangle=1/2$. The expansion recovers the following quadratic form after the on-shell reductions.

$$
\frac{L_{2k}}{\mathcal V}=
-\frac{\dot Z^2}{2}+B\alpha\dot Z+\frac{\Sigma\alpha^2}{2}
+\xi(\dot Z-\Delta Z-D\alpha)+\frac{Fq Z^2}{2}+Gq\alpha Z.
$$

The derivative of the background density in $N$ multiplies $\alpha Z$ and vanishes by the background lapse equation. The linked terms $r_p Z\dot Z+L_0 Z^2$ form the total derivative of $\mathcal V r_p Z^2/2$ divided by $\mathcal V$, since the transverse background Euler equation gives $d(\mathcal V r_p)/dt=2\mathcal V L_0$. This specifies the canonical boundary convention used in the comparison. Here $r_p=-2(p+\ell)+2b/3$ and $L_0=-p^2-2p\ell+b(2p+\ell)/3+P$.

Vary with respect to $\alpha$ and $\xi$, and use $\partial (L_{2k}/\mathcal V)/\partial\dot Z$ for the mode momentum density. The tensor terms appear as derivatives of the mixed Hamiltonian at fixed tensor momentum. They are integrated directly against sine and cosine quadrature, including shift advection.

The symbolic $2k$ matrix in $(\dot Z,\alpha,\xi)$ has determinant $-C$, with $C=\Sigma+2BD-D^2$. In particular, at $D=0$ its solution gives $\dot Z=\Delta Z+h_\xi$. Retaining the homogeneous shape and volume, use $\zeta_0=(w-E)/2$, $E=\eta_0$ and zero homogeneous shift in the same exact density. Differentiating its quadratic part in $(\dot w,\dot E,\alpha_0)$ yields a second matrix with determinant $-2C$. The matrix includes both canonical momenta. Time differentiation of the momentum densities adds the $\dot{\mathcal V}/\mathcal V=3H$ dilution. On the stated branch the source solver never needs division by $D$.

The script compares the signed tensor source, scalar stationarity solution, homogeneous solution, and forced cubic evolution throughout the transport. It evaluates the cubic projection at 114,337 right-hand-side calls. The separate lower-order comparisons include four extra calls for saved restart-slice fields. The observed maximum absolute pointwise differences were $4.3\times10^{-22}$ for the mixed source, $5.3\times10^{-17}$ for the $2k$ solve, $3.8\times10^{-14}$ for the homogeneous solve, and $1.6\times10^{-22}$ for the cubic tensor projection. See the [numerical receipt](receipt.json).

This reproduces the restricted equations and evolution for the archived finite-time branch. It leaves the covariant completion, full nonlinear constraints, nonaxial propagation, controlled amplitude range, and physically selected incoming boundary conditions open.

## Reproduce

From the repository root, with Python 3.12, NumPy, SciPy, SymPy and mpmath:

    python -B research/stewards_validation/cubic-lower-order-audit/audit.py \
      papers/cubic-boundary-response research/stewards_validation/cubic-lower-order-audit/receipt.json

The reference run took about 21 seconds on the Pro CPU.
