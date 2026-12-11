# Linear axial transfer through the DHOST constraint zero

## Result and scope

On the reconstructed positive-$g$ Case 1 Bianchi I trajectory, each of the
four sampled finite axial wavenumbers has a regular two-dimensional scalar
transfer through $D=0$. The 1% incoming-shear trajectory with the mixed
correction gives a curvature change of 6.349816–6.350980 ppm from unit
incoming curvature and zero incoming normalized momentum between the two
internal $g=1$ slices. The normalized outgoing momentum from the same seed
varies with wavenumber and changes sign between sampled ratios 0.25 and 0.50
for this case. These figures describe an internal, linear, axial transfer
with specified normalization and initial data. The calculation supplies
neither an initial quantum state nor a late-time observable spectrum, and
its evidence is bounded to the stated background, correction choices, time
interval, and wavenumbers. Oblique scalar–tensor dynamics, nonlinear transfer,
effective-theory cutoff control, and exterior matching are outside its scope.

## Background and gauge

Use the reduced Planck mass equal to one, cosmic time, metric scale factors
$a_\perp,a_\parallel$, and the monotonically increasing field as the numerical
clock. Write $H=(2p+\ell)/3$, $p=H-s$, $\ell=H+2s$, and
$\mathcal V=a_\perp^2a_\parallel$. Then $\sigma^2=3s^2$ and
$\dot s=-3Hs$. The bounce initial slice has $\phi=H=0$, positive
$y=\dot\phi$, and unit scale factors. Choose $s_b=0$ or
$s_b\simeq1.77251\times10^{-6}$ by imposing
$3s^2/\rho\simeq0.01$ on the contracting entry slice.

The scalar functions are

$$
\begin{aligned}
K(X,\phi)&=(1-g(\phi))X+\beta X^2-V(\phi),
&Q(X)&=\gamma X,\\
g(\phi)&=\frac{2.2}{e^{-\sqrt{200}\phi}+e^{\sqrt{200}\phi/2}},
&V(\phi)&=\frac{-2\times10^{-8}}{e^{-\sqrt{20}\phi}+e^{100\sqrt{20}\phi}},\\
\beta&=5,&\gamma&=0.003 .
\end{aligned}
$$

In the background $X=y^2/2$, $b=\gamma y^3$, and
$\rho=(1-g)X+3\beta X^2+3Hb+V$. The Friedmann equation is
$3H^2=\rho+3s^2$. The higher derivative term proportional to
$f(X){}^{(3)}R$ vanishes on this flat homogeneous background. The two
tested perturbation polynomials are $f=300X^2+6\times10^5 X^3$ (mixed) and
$f=2\times10^6 X^3$ (pure cubic in $X$, used here in the quadratic action).
The positive profile gives $g(0)=+1.1$ and follows the antecedent
Cai–Easson–Brandenberger construction. The Case 1 preprint prints
$g(0)=-g_0$. On the declared isotropic $H=\phi=0$ slice the reconstruction
reports $\dot H\simeq+2.274\times10^{-4}$ for the positive profile and
$\dot H\simeq-10^{-8}$ for the printed sign. This calculation uses its own
initial data and does not identify the original authors' numerical convention.

The entry and exit fields are $-0.020392528009241486$ and
$0.0931431588607898$, respectively. Use uniform-field gauge with
$h_{xx}=h_{yy}=a_\perp^2 e^{2\zeta}$, $h_{zz}=a_\parallel^2$,
$N=1+\alpha$, and $\xi=\partial_z N^z$ for a real Fourier mode along
the symmetry axis. Define

$$
D=p-b/2,\quad B=p+\ell-b,\quad \Delta=\ell-p,\quad
F=1+f,\quad G=F-2Xf_X,\quad q=K_{\rm phys}^2=k^2/a_\parallel^2.
$$

The on-shell quadratic Fourier-mode Lagrangian is

$$
\begin{aligned}
L/\mathcal V={}&-\dot\zeta^2+2B\alpha\dot\zeta+\Sigma\alpha^2
+2\xi(\dot\zeta-\Delta\zeta-D\alpha)+Fq\zeta^2+2Gq\alpha\zeta,\\
\Sigma={}&XK_X+2X^2K_{XX}-p^2-2p\ell+2(2p+\ell)b.
\end{aligned}
$$

The gradient-independent $\zeta^2$ and $\alpha\zeta$ terms vanish by
the transverse background Euler equation and lapse constraint, respectively.
With $u=-\dot\zeta+B\alpha+\xi$ and
$\mathsf P=\mathcal V u$ (half the canonical momentum in this convention),
the shift and lapse constraints and Hamiltonian evolution are

$$
\begin{aligned}
C&=\Sigma+2BD-D^2=XK_X+2X^2K_{XX}+3Hb+\tfrac34 b^2,\\
J&=(B-D)\Delta+Gq,\\
C\alpha&=Du-J\zeta,&\dot\zeta&=\Delta\zeta+D\alpha,\\
\xi&=u+\dot\zeta-B\alpha,&
\dot{\mathsf P}&=\mathcal V(Fq\zeta+Gq\alpha-\Delta\xi).
\end{aligned}
$$

Let $n=\mathcal V_{\rm in}|H_{\rm in}|$ and $w=n/\mathcal V$.
Writing the equations in the basis $Y=(\zeta,\mathsf P/n)^\mathsf T$ gives

$$
\frac{dY}{d\phi}=\frac{1}{y}
\begin{pmatrix}
\Delta-DJ/C & wD^2/C\\
(Fq-\Delta^2-J^2/C)/w & -\Delta+DJ/C
\end{pmatrix}Y.
$$

This generator has zero trace, so the determinant of the fundamental matrix
starting at the identity is one. At $D=0$, $C\alpha=-J\zeta$ and
$\dot\zeta=\Delta\zeta$. The root is at
$\phi\simeq0.0012135543$ (isotropic) and $0.0020909625$ (sheared), with
$C\simeq7.2996630\times10^{-4}$ and $7.7602792\times10^{-4}$,
respectively. The regular system and reconstructed lapse and shift
divergence are finite there. At each nonzero $k$, $N^z=\xi/(ik)$
in complex Fourier notation. Away from the root the eliminated action has
kinetic coefficient $\mathcal A=C/D^2$. The $D^{-2}$ behavior of this
coefficient is an elimination singularity on the tested path.

In the isotropic $k\to0$ continuation, $q=\Delta=J=0$. Unit incoming
curvature therefore stays constant, and $\mathsf P$ is conserved for
either basis input. The upper-right entry is

$$
T_{12}=\int_{\phi_{\rm in}}^{\phi_{\rm out}}\frac{wD^2}{yC}\,d\phi.
$$

This is a continuation of the finite-wavenumber system. The derivation
does not use the shift inversion at exactly $k=0$ or make a statement
about the independent homogeneous constraint count.

## Numerical evidence

- The entry ratios $K_{\rm in}/|H_{\rm in}|=(0.05,0.10,0.25,0.50)$
  give 16 transfer matrices over the two backgrounds and two correction
  polynomials. Matrix columns are the outputs of the two unit inputs in
  $Y$. The transfer is close to identity in this normalization. For
  example, mixed with 1% incoming shear at ratio 0.50 gives
  $T_{11}=1.0000063498160567$, $T_{12}=9.91700072644698\times10^{-8}$,
  $T_{21}=4.763129382286955\times10^{-6}$, and
  $T_{22}=0.999993650224735$.
- The full original receipt matches the local replay byte for byte.
  Across 16 matrices its maximum determinant defect is
  $6.66\times10^{-16}$ and the source run's maximum change at tighter
  tolerances is $2.11\times10^{-15}$. The reduced-action comparison
  is performed separately on either side of the root with an exclusion
  $|\phi-\phi_{D=0}|\le 0.001$. It provides an off-root equivalence
  check using regular-solution restart data.
- The independent fixed-step calculation uses the displayed traceless
  generator on the shared background trajectories. This checks transfer
  implementation and refinement without claiming an independent
  background derivation. See [VERIFICATION.md](VERIFICATION.md).

## Figure captions

1. **Curvature histories through the constraint zero.** Left, curvature
   change relative to unit incoming curvature and zero incoming
   momentum. Right, curvature sourced by unit incoming normalized
   momentum and zero incoming curvature. Both panels compare the mixed
   correction at $K_{\rm in}/|H_{\rm in}|=0.50$. Dotted lines mark the
   respective $D=0$ locations.
2. **Constraint coefficients near the crossing.** The shift-reduction
   denominator $D$ vanishes at the respective dotted lines. The
   Hamiltonian lapse coefficient $C$ remains positive there on both
   trajectories. The displayed field interval zooms in on the roots.
3. **Outgoing normalized momentum versus entry wavenumber.**
   $T_{21}$ is the exit value of $\mathsf P/n$ from unit curvature
   and zero normalized momentum at entry. Markers give the four sampled
   ratios for each branch and correction. Connecting lines guide the eye.

## Provenance and citations

- The branch reference resolves to
  `219f8ab74431bd48f064563f0faeb42e515a1984`. The original principal-symbol
  screen and regular transfer are [PR #16](https://github.com/houstongolden/bigbounce/pull/16)
  and [PR #17](https://github.com/houstongolden/bigbounce/pull/17).
- Model sign, gauge fixing, principal coefficients, and parameter choices
  are recorded in the [axial screen](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/REPORT.md).
  The action and regular evolution are recorded in the [transfer notes](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/REGULAR-TRANSFER.md).
  The full original values are in the [committed receipt](https://github.com/houstongolden/bigbounce/blob/219f8ab74431bd48f064563f0faeb42e515a1984/research/stewards_validation/bianchi-dhost-axial/regular-transfer-results.json).
- Ilyas et al., Case 1, supplies the model baseline. Cai, Easson, and
  Brandenberger, Eq. 15, supplies the antecedent positive profile. Mironov,
  Rubakov, and Volkova, §2, supplies the isotropic precedent for
  regular evolution through the eliminated-action singularity.
  [Ilyas et al.](https://arxiv.org/html/2002.08269v2#S4.SS1),
  [Cai, Easson, and Brandenberger](https://arxiv.org/html/1206.2382#S2.SS3),
  [Mironov, Rubakov, and Volkova](https://arxiv.org/abs/1807.08361).
- The three literature references appear in the repository notes and have
  no matching bibliography entries in the pinned tree. The seed file
  contains the three verbatim arXiv BibTeX exports. [Ilyas export](https://arxiv.org/bibtex/2002.08269),
  [Cai export](https://arxiv.org/bibtex/1206.2382),
  [Mironov export](https://arxiv.org/bibtex/1807.08361).
