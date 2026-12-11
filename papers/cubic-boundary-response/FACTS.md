# Incoming-state dependence of the cubic curvature harmonic

On one finite, axially symmetric Bianchi I DHOST bounce branch, the outgoing intrinsic-curvature third harmonic depends on the incoming nonlinear state even with the same linear wave. Carrying all 14 variables across either restart leaves the harmonic unchanged at the measured precision. Keeping only the linear pair and resetting the higher-order data on the contracting $g=1$ slice lowers the harmonic by a factor of 446.6. At fixed lower-order data and cubic canonical momentum, changing the incoming transverse third-harmonic coordinate produces an affine response and permits cancellation of this one outgoing coefficient.

## Branch and preparation

Use reduced Planck units, $X=\dot\phi^2/(2N^2)$, $K(X,\phi)=(1-g)X+\beta X^2-V$, and $Q(X)=\gamma X$. The action is the Case 1 ADM reconstruction with an intrinsic three-curvature term $F(X){}^{(3)}R/2$, with $F=1+f$ and $f=2\times10^6 X^3$. The other coefficients are $\beta=5$ and $\gamma=0.003$. The code uses these profiles directly:

$$
g(\phi)=\frac{2.2}{e^{-\sqrt{200}\,\phi}+e^{\sqrt{200}\,\phi/2}},
\qquad
V(\phi)=\frac{-2\times10^{-8}}{e^{-\sqrt{20}\,\phi}+e^{100\sqrt{20}\,\phi}}.
$$

The positive profile gives $g(0)=1.1$, following the antecedent of Cai, Easson and Brandenberger. The sign matters for the reconstructed bounce. The source-sign control in upstream `REPORT.md` reports $\dot H<0$ at the declared isotropic $H=\phi=0$ slice for the opposite printed sign. The branch is a specified reconstruction from the published Case 1 parameters. [Ilyas et al., Case 1](https://arxiv.org/html/2002.08269v2#S3.SS1) · [Cai, Easson and Brandenberger, Eq. 15](https://arxiv.org/html/1206.2382#S2.SS3)

Write $H_\perp=H-s$, $H_\parallel=H+2s$, $\dot s=-3Hs$ and $\mathcal V=a_\perp^2a_\parallel$. The background initial slice has $H=\phi=0$ and all scale factors equal to one. Its positive field velocity solves $3H^2=\rho+3s^2$, with $\rho=(1-g)X+3\beta X^2+3\gamma H\dot\phi^3+V$ at $N=1$. The reference shear fraction $3s^2/\rho$ is 0.01 at the contracting $g=1$ root, $\phi_\mathrm{ref}=-0.020392528009241486$. The outgoing $g=1$ root is $\phi_\mathrm{out}=0.0931431588607898$. The linear reference standing-wave phase is $-0.19591301811713094\pi$, selected from the parent peak-phase run. Fix $K_\mathrm{ref}/|H_\mathrm{ref}|=0.5$, with proper wavenumber $K=k/a_\parallel$ and comoving $k=8.906660565627987\times10^{-6}$.

Initialize at $\phi_\mathrm{in}=-0.16$ with the earlier linear pair from the committed entry-slice scan and twelve zero higher-order data. The first-order trajectory is held fixed in all transport and cubic displacement controls. Use $H_*=|H_\mathrm{in}|=1.0702183593630958\times10^{-5}$ and $P_*=\mathcal V_\mathrm{in}H_*=1.094606789093913\times10^{-5}$ across every leg, including the restart. Carry the full vector at $\phi=-0.08$ and at $\phi_\mathrm{ref}$. The reset control at $\phi_\mathrm{ref}$ retains the carried first two entries, with the remaining twelve set to zero. Constraint fields are reconstructed in both controls.

## Evolution and projection

In the source's code order the dimensionless state is

$$
(A,P,w,\eta_0,P_w,P_\eta,Z,P_Z,a_{1,0},P_{1,0},a_{1,2},P_{1,2},a_3,P_3).
$$

Here $w$ and $\eta_0$ are the homogeneous volume and axial log-scale perturbations. Their momentum amplitudes are scaled by $H_*$ in the homogeneous equations. $Z$ is the scalar $2k$ amplitude, and the remaining three pairs separate the cubic tensor fundamental into its homogeneous and second-harmonic source responses plus the tensor $3k$ response. $P$, $P_Z$ and the three cubic momentum amplitudes use the common $P_*$ normalization, with the source's half-canonical convention. Let $v=P P_*/\mathcal V=\dot A$. The linear momentum obeys $\dot P=-(\mathcal V/P_*) F K^2 A$.

Define $b=\gamma\dot\phi^3$, $D=H_\perp-b/2$, $B=H_\perp+H_\parallel-b$, $\Delta=H_\parallel-H_\perp$, $G=F-2Xf_X$, $q_2=4K^2$, and

$$
\begin{aligned}
\Sigma &= X(1-g+2\beta X)+4\beta X^2-H_\perp^2-2H_\perp H_\parallel+6Hb,
&
C&=\Sigma+2BD-D^2,\\
J&=(B-D)\Delta+Gq_2, &
(h_Z,h_\alpha,h_\xi)&=\left(-\frac{v^2+F(KA)^2}{2},\frac{v^2-G(KA)^2}{4},-\frac{vA}{4}\right).
\end{aligned}
$$

With $u_Z=P_ZP_*/\mathcal V$, the regular constrained $2k$ response is

$$
\begin{aligned}
C\alpha_2&=Du_Z-JZ+h_\alpha-(B-D)h_\xi, &
\dot Z&=\Delta Z+D\alpha_2+h_\xi,\\
\xi_2&=u_Z+\dot Z-B\alpha_2, &
\dot P_Z&=\frac{\mathcal V}{P_*}(Fq_2 Z+Gq_2\alpha_2-\Delta\xi_2-h_Z).
\end{aligned}
$$

For the homogeneous response, set $p=H_\perp$, $\ell=H_\parallel$, $r=(-2(p+\ell)+2b/3,-2p+b/3)$, $W=(p-b/2,\ell-b/2)$, and $m=p^2+2p\ell-b(2p+\ell)/3-K(X,\phi)$, where $K(X,\phi)$ is the scalar Lagrangian rather than the proper wavenumber. Define $(a,d)=H_*(P_w,P_\eta)$, $(j_1,j_2)=(2a-r_1w,a+d-r_2w)$, $T=v^2/2$, and $Q_T=(KA)^2/2$. Then

$$
\begin{aligned}
\alpha_0&=(W_1j_1+W_2j_2+T+GQ_T)/(2C),\\
(l_1,l_2)&=(-j_2/2+W_1\alpha_0,(j_2-j_1)/2+W_2\alpha_0),\\
(\dot w,\dot\eta_0,\dot a,\dot d)&=(2l_1+l_2,l_2,-3Ha-mw+r_1l_1+r_2l_2+T-FQ_T,-3Hd+2FQ_T).
\end{aligned}
$$

For the cubic tensor equations, use $c_0=\alpha_0-w$, $d_0=F(w-2\eta_0)+G\alpha_0$, $c_2=\alpha_2-2Z$, and $d_2=2FZ+G\alpha_2$. With $j\in\{1,3\}$, $s_1=-1$, $s_3=+1$, and $\delta_{j1}$ the Kronecker delta, the source-resolved fundamental entries sum to $a_1=a_{1,0}+a_{1,2}$ and $P_1=P_{1,0}+P_{1,2}$. The equations for these sums and the third harmonic are

$$
\begin{aligned}
\dot a_j&=\frac{P_*P_j}{\mathcal V}+(\delta_{j1}c_0+c_2/2)v+s_j\xi_2 A/4,\\
\dot P_j&=\frac{\mathcal V}{P_*}\left[-j^2 F K^2 a_j
-jK^2(\delta_{j1}d_0+s_jd_2/2)A+j\xi_2v/4\right].
\end{aligned}
$$

Divide each time rate by $\dot\phi>0$ for evolution in $\phi$. The constraint reconstruction divides by $C$ and permits integration through $D=0$ on the sampled branch.

On a fixed scalar-clock slice with labeled transverse Killing directions, use proper axial phase $u=2\pi d/L$ at proper distance $d$ from the labeled reflection plane and proper wavelength $L$. Let the transverse log warp factors be $p_x=p_0+\zeta+t$ and $p_y=p_0+\zeta-t$. Subtracting the two Ricci eigenvalues gives

$$
\frac{R^x{}_x-R^y{}_y}{2(2\pi/L)^2}=-t_{uu}-2\zeta_u t_u,
\qquad
t=\varepsilon A\cos u+\varepsilon^3(a_1\cos u+a_3\cos 3u),
\qquad
\zeta=\varepsilon^2 Z\cos 2u.
$$

The dimensionless observable is the coefficient of $\varepsilon^3\cos 3u$, $\mathcal R_3=9a_3+2AZ$. The gradient product supplies $+2AZ$ at $3k$ and $-2AZ$ at $k$. Switching to the unperturbed wavelength shifts the cubic fundamental only. Swapping the labeled transverse directions reverses the sign of the Ricci difference.

Hold the lower orders fixed. The difference between two solutions varying only $a_{3,\mathrm{in}}$ obeys $d(\mathcal V\,\delta\dot a_3)/dt=-9\mathcal V F K^2\delta a_3$, with $\delta P_{3,\mathrm{in}}=0$. If $U$ is the resulting unit-displacement coordinate at exit, then
$$
\mathcal R_3(a_{3,\mathrm{in}})=\mathcal R_3(0)+9U a_{3,\mathrm{in}},
\qquad
a_{3,\mathrm{in}}^*=-\mathcal R_3(0)/(9U).
$$
The independent check exponentiates the frozen two-component generator on a midpoint grid. A separate full-system evolution initializes the root estimated from a positive $10^{-4}$ displacement probe.

## Numerical claims

| Quantity | Value |
| --- | ---: |
| Direct outgoing $\mathcal R_3$, DOP853 | $1.952892248168804\times10^{-3}$ |
| Highest absolute change over complete-state restarts | $7.59\times10^{-17}$ |
| Absolute difference between direct DOP853 and Radau exits | $7.76\times10^{-16}$ |
| Reset outgoing $\mathcal R_3$, DOP853 | $4.372992414772722\times10^{-6}$ |
| Direct-to-reset ratio | $446.6$ |
| DOP853 slope per unit $a_{3,\mathrm{in}}$ | $8.999061598608058$ |
| DOP853 tuned $a_{3,\mathrm{in}}^*$ | $-2.1701065458545923\times10^{-4}$ |
| Highest absolute cancelled $\mathcal R_3$ at baseline tolerance | $2.23\times10^{-15}$ |

The [verification report](VERIFICATION.md) documents a byte replay of the committed receipt, full transported-state comparisons and refinement of the solver tolerances. The entry-slice scan is a committed input. The transport replay uses its fixed wavenumber, clock slices, early linear pair, phase and two endpoint benchmarks.

## Scope

The direct/reset comparison tests distinct higher-order preparations of a matched linear wave. The restart check tests evolution of a single preparation across computational interfaces on the same background. The transverse displacement changes incoming intrinsic curvature and is free at the retained perturbative order. The tuned zero concerns one dimensionless harmonic at one exit slice. The computation is a finite-time, fixed-polarization, axial perturbative calculation at one comoving mode and one reference background shear. It assigns no physical probability or naturalness prior to the cancelling data. An exterior, a cosmological state prescription, observable transfer, angular dependence and an EFT validity scale are outside this calculation.

## Figure captions

1. **Full-state restarts.** Direct outgoing coefficient, complete-state restart at $\phi=-0.08$, complete-state restart at the contracting $g=1$ slice, and reset retaining only the linear pair at that slice. Horizontal scale is logarithmic. The solver markers are vertically offset for visibility.
2. **Affine boundary cancellation.** Outgoing $\mathcal R_3$ as a function of the incoming cubic coordinate at fixed canonical momentum and fixed lower-order data. The line is the affine prediction using the independent midpoint propagator and the DOP853 intercept. The diamond shows the fresh DOP853 integration at the root inferred from the full-system finite difference.

## Provenance and replay

The #40 study commit is `f30845d5bb1c9c5309428f4bb851b02ff5b6abeb`. Sources and unchanged input receipts were taken from `origin/codex/dhost-cubic-exterior-bridge` (`219f8ab74431bd48f064563f0faeb42e515a1984`) under `research/stewards_validation/bianchi-dhost-axial/`. The packaged helper modules retain the executed definitions and omit unrelated entry points. The transport script uses the packaged data path and exposes solver tolerances for the refinement runs.

Upstream `TENSOR-STATE-TRANSPORT.md` cites Ilyas et al. (`ilyas2020dhostbounce`). The positive-profile discussion in upstream `REPORT.md` also cites Cai, Easson and Brandenberger (`cai2012nonsingularbouncingcosmology`). Neither record matched an entry in the repo BibTeX files. The seeds are the arXiv BibTeX exports. [Ilyas export](https://arxiv.org/bibtex/2002.08269) · [Cai et al. export](https://arxiv.org/bibtex/1206.2382)

From this package directory:

```sh
OPENBLAS_NUM_THREADS=1 ~/Code/.venvs/bigbounce-papers/bin/python -B code/verify_transport.py
~/Code/.venvs/bigbounce-papers/bin/python -B code/make_figures.py
```
