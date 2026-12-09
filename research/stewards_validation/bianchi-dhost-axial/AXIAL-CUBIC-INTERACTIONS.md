# Axial cubic interactions through the DHOST constraint zero

For the positive-profile Case 1 branch with 1% incoming shear and $f(X)=2\times10^6X^3$, the collinear cubic Hamiltonian with one fixed tensor polarization is regular through $D=0$ for fixed nonzero axial modes. The exact-action check and Fourier reconstruction include the shift advection term. This result supplies cubic interactions in one sector of the full theory. The coupled strong-coupling cutoff remains undetermined. [Parent cutoff and initial-state audit](CUTOFF-AND-MATCHING.md)

![Constraint coefficients and four regular mixed-vertex coefficients on the one-percent-shear branch](axial-cubic-crossing.png)

The lower panel uses the signed triad $(-2k,3k,-k)$ at scalar-leg $K_\mathrm{in}/|H_\mathrm{in}|=0.5$. Bars indicate momenta in units of $\mathcal V_\mathrm{in}|H_\mathrm{in}|$, with the half-canonical momentum convention below. The coefficients are off-shell Hamiltonian coefficients in these coordinates. All dimensional values use reduced Planck units.

## Restricted action and reduction

Use uniform-field time slices and the axial spatial gauge at nonzero axial wavenumber. The transverse metric entries are $a_\perp^2e^{2(\zeta+t)}$ and $a_\perp^2e^{2(\zeta-t)}$. The axial entry is $a_\parallel^2$. Write $p=H_\perp$, $\ell=H_\parallel$, $\mathcal V=a_\perp^2a_\parallel$, $N=1+\alpha$, $N^z=n$, $\xi=n'$ and $b=\gamma\dot\phi^3$. A prime differentiates along the comoving axial coordinate. The reflection symmetries of this fixed-polarization sector remove the transverse shifts and the other tensor polarization. Its exact extrinsic-curvature eigenvalues are
$$
\frac{p+U+W}{N},\qquad
\frac{p+U-W}{N},\qquad
\frac{\ell-\xi}{N},\qquad
U=\dot\zeta-n\zeta',\quad W=\dot t-nt'.
$$
The spatial scalar curvature is $R^{(3)}=a_\parallel^{-2}(-4\zeta''-6\zeta'^2-2t'^2)$. Substitution in the Case 1 action gives
$$
\frac{\mathcal L}{\mathcal V}=e^{2\zeta}
\left[\frac{W^2-(p+U)^2-2(p+U)(\ell-\xi)}{N}
+\frac{b\,[2(p+U)+\ell-\xi]}{3N^3}
+N P(\phi,X/N^2)+\frac{N F(X/N^2)R^{(3)}}2\right].
$$
Here $X=\dot\phi^2/2$ is the background value, $P=(1-g)X+\beta X^2-V$, $F=1+f$, and $G=F-2XF_X$. The expression also determines the pure scalar cubic term by expanding to order three with $t=0$. The code computes the full cubic density coefficient and independently checks it by differentiating the exact geometric expression. [Case 1 ADM formulation](https://arxiv.org/html/2002.08269v2#S3.SS1)

The Legendre transform at fixed canonical coordinates gives $H_3=-L_3$ at the linear velocities and linear auxiliary solution. Second-order corrections multiply the first-order stationarity conditions and vanish. Adopt the same quadratic endpoint convention as [the regular transfer](REGULAR-TRANSFER.md). Define $u=\mathsf P_\zeta/\mathcal V$, $v=\mathsf P_t/\mathcal V=\dot t$ at linear order, where $\mathsf P$ is half the canonical momentum. The mixed term becomes
$$
\frac{\mathcal H_{\zeta tt}}{\mathcal V}
=(\alpha-2\zeta)v^2+2nvt'+(2F\zeta+G\alpha)\frac{(t')^2}{a_\parallel^2}.
$$
For a scalar leg $k_s\ne0$, use $D=p-b/2$, $\Delta=\ell-p$, $B=p+\ell-b$, $C=\Sigma+2BD-D^2$, and $J=(B-D)\Delta+G k_s^2/a_\parallel^2$ as in the regular transfer. Then $\alpha=(Du-J\zeta)/C$, $\xi=u+\Delta\zeta+(D-B)\alpha$ and $n=\xi/(ik_s)$. Each term is finite at $D=0$ when $C\ne0$. The same argument applies to the pure scalar cubic density for a fixed collinear triad with all legs nonzero. For the mixed triad $k_s+k_a+k_b=0$, the coefficient after dividing by $2\mathcal V$ is
$$
-(2\zeta-\alpha)v_a v_b+
\frac{\xi}{k_s}(k_b v_a t_b+k_a v_b t_a)
-(2F\zeta+G\alpha)\frac{k_a k_b}{a_\parallel^2}t_a t_b.
$$
The factor of two accounts for the two tensor permutations.

## Numerical verification and limits

- For the sheared background, $D=0$ at $\phi=0.002090962502$, where $C=7.76027917\times10^{-4}$. The smallest sampled $C$ over the internal interval was $3.8395\times10^{-8}$. The calculation tested four scalar-leg entry ratios between 0.05 and 0.50 and two signed triads, $(-2k,k,k)$ and $(-2k,3k,-k)$.
- Reconstructing the mixed Fourier coefficient by spatial quadrature changed it by at most $1.7\times10^{-16}$ in the scaled basis. A separate finite-difference derivative of the exact ADM action checked six mixed coefficients on the physical background, at the crossing and at offsets of $\pm10^{-6}$. Its maximum scaled error was $4.1\times10^{-17}$. The 32-point high-precision full-density test had maximum absolute cubic error $1.5\times10^{-20}$.
- Tightening the background solver tolerance changed the scaled coefficients by at most $2.7\times10^{-12}$. The receipt contains all eight mixed phase-space coefficients in lexicographic order over the coordinate and momentum basis for the scalar and two tensor legs, with the physical momentum unit fixed at $\mathcal V_\mathrm{in}|H_\mathrm{in}|$. Each reported interaction coefficient is divided by $|H_\mathrm{in}|^2$. The continuous track columns are $\phi,D,C$ and those eight coefficients. [Numerical receipt](axial-cubic-results.json)
- The exact restriction holds for the stated gauge and finite axial triads. A zero-momentum leg requires a separate treatment of homogeneous lapse, shear, and spatial zero modes. At higher order, opposite-momentum modes can source a homogeneous perturbation. The calculation does not impose a global condition eliminating that response. A physical cutoff also requires non-collinear cubic and quartic interactions, normalized on-shell amplitudes, and a controlled scattering regime. [Anisotropic unitarity comparison](https://arxiv.org/abs/2505.07794)

## Reproduce

Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2. Execution used the Pro CPU. Independent Codex/Astra passes checked the perturbative Legendre reduction, the mixed vertex and the homogeneous-mode caveat.

    OPENBLAS_NUM_THREADS=1 python -B axial_cubic.py > axial-cubic-replay.json
    cmp axial-cubic-results.json axial-cubic-replay.json
    python -B plot_axial_cubic.py
