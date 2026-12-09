# Axial mode transfer through the DHOST constraint zero

The positive-$g$ Case 1 Bianchi I branch in [the axial principal-symbol study](https://github.com/houstongolden/bigbounce/pull/16) admits regular finite-wavelength axial scalar evolution through the zero of $D=H_\perp-\gamma\dot\phi^3/2$. On the branch with 1% incoming shear, a unit curvature perturbation and zero incoming momentum gains approximately 6.35 parts per million in curvature between the two $g=1$ slices for the mixed DHOST correction. The scale-dependent transfer matrices, normalization, and convergence checks are included in [the numerical receipt](regular-transfer-results.json).

![Axial transfer in the sheared branch](regular-axial-transfer.png)

## Regular equations

Use uniform-field gauge, the residual axial spatial gauge of the principal-symbol study, $p=H_\perp$, $\ell=H_\parallel$, $b=\gamma\dot\phi^3$, $\Delta=\ell-p$, $B=p+\ell-b$, $q=k^2/a_\parallel^2$, $\mathcal V=a_\perp^2a_\parallel$, $F=1+f$, and $G=F-2Xf_X$. With lapse perturbation $\alpha$, shift divergence $\xi=\partial_zN^z$, and curvature $\zeta$, the on-shell quadratic Lagrangian density for the real Fourier coefficient is

$$
\frac{L}{\mathcal V}=-\dot\zeta^2+2B\alpha\dot\zeta+\Sigma\alpha^2+
2\xi(\dot\zeta-\Delta\zeta-D\alpha)+Fq\zeta^2+2Gq\alpha\zeta,
\qquad
\Sigma=XK_X+2X^2K_{XX}-p^2-2p\ell+2(2p+\ell)b.
$$

The gradient-independent $\zeta^2$ and $\alpha\zeta$ coefficients vanish by the transverse background Euler equation and the background lapse constraint, respectively. Define $u=-\dot\zeta+B\alpha+\xi$, so $\mathsf P=\mathcal V u$ is half the canonical momentum in these action conventions. The shift and lapse equations and the momentum evolution give

$$
\begin{aligned}
C &= \Sigma+2BD-D^2, & J &= (B-D)\Delta+Gq,\\
C\alpha &= D u-J\zeta, & \dot\zeta &= \Delta\zeta+D\alpha,\\
\xi &= u+\dot\zeta-B\alpha,\qquad &
\dot{\mathsf P} &= \mathcal V(Fq\zeta+Gq\alpha-\Delta\xi).
\end{aligned}
$$

At the zero of $D$, $\dot\zeta=\Delta\zeta$ and $C=7.7603\times10^{-4}$ in the sheared solution. At any of the four sampled nonzero axial wavenumbers, finite shift divergence also gives a finite Fourier shift. The method is consistent with the established isotropic distinction between a singular eliminated action and a regular evolution system. [Mironov, Rubakov and Volkova, §2](https://arxiv.org/abs/1807.08361)

## Numerical checks and scope

- Evolved mixed and cubic DHOST corrections, with zero and 1% incoming shear, at four entry ratios $K_\mathrm{in}/|H_\mathrm{in}|=0.05,0.10,0.25,0.50$. Each transfer uses basis columns in $(\zeta,\mathsf P/[\mathcal V_\mathrm{in}|H_\mathrm{in}|])$ with $a_\parallel(0)=1$. Entry and exit are the contracting and expanding roots of $g(\phi)=1$ for the positive-$g$ profile.
- Maximum absolute determinant defect across the 16 transfer matrices was $6.7\times10^{-16}$. The independent reduced-action calculation away from the zero agreed within $1.8\times10^{-14}$, and tightening the solver and background tolerances changed entries by at most $2.2\times10^{-15}$. The isotropic $k\to0$ continuation agreed with direct quadrature within $2.2\times10^{-17}$.
- The model baseline is the positive-$g$ profile specified in the parent study, based on [Ilyas et al., Case 1](https://arxiv.org/html/2002.08269v2#S4.SS1). This transfer characterizes the two internal slices and the axial sector. Predicting an observable spectrum requires oblique scalar–tensor evolution, control of the effective-theory cutoff, and matching to initial and final cosmological regimes.
- Numerical execution on Houston's Pro via Codex and an independent Codex/Astra derivation of the regular equations and on-shell cancellations. Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1, and Matplotlib 3.11.2.

## Reproduce

Run from this directory with the versions above.

    python regular_axial.py > regular-replay.json
    cmp regular-transfer-results.json regular-replay.json
    python plot_regular_axial.py
