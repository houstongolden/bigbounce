# DHOST corrections that pass an axial Bianchi I stability screen

Two higher-derivative corrections retain positive axial scalar kinetic
and gradient coefficients in a numerical screen with 1% incoming shear,
away from the zero of the unitary-gauge shift denominator. The mixed
correction has a minimum axial scalar sound speed squared of 0.03054
on the specified trajectory. Its isotropic control has a minimum of
0.00500. Both calculations use the same bounce parameters.

## Source-sign control

This screen uses the Case 1 action and the numerical parameters of
[Ilyas et al., DHOST Bounce, §§3–4](https://arxiv.org/html/2002.08269v2#S4).
The preprint prints $g(0)=-g_0$ in its profile with $g_0=1.1$, while
the cited [Cai–Easson–Brandenberger construction, Eq. 15](https://arxiv.org/html/1206.2382#S2.SS3)
uses $g(0)=+g_0$ and explicitly requires $g_0>1$. At the declared
isotropic slice $H=\phi=0$, the constraint gives $\dot H=-1.00\times10^{-8}$
with the printed sign and $\dot H=+2.274\times10^{-4}$ with the
antecedent sign. The results below use the positive profile.
This is a specified reconstruction with $\phi=0$ at the volume
bounce. It does not establish the original figure's initial data or
what sign the authors used in their numerical code.
Claude Code Sonnet 5.5 on the Pro independently recovered both
local signs and magnitudes. The sign of the linear-in-$X$ term alone
is insufficient to infer the perturbation kinetic coefficient.

## Background and axial reduction

Set the reduced Planck mass to one. Use $X=\dot\phi^2/(2N^2)$ in
unitary gauge, $Q=\gamma X$, and the published $K(X,\phi)$ and
$f(X)$ polynomials. $K$ is the scalar Lagrangian, distinct from
the trace of the extrinsic curvature. The DHOST contribution
$f(X)\,{}^{(3)}R/2$ vanishes on homogeneous flat Bianchi I.
The braiding coefficient in the ADM action, after integration by
parts, is $\gamma(\dot\phi/N)^3/3$ multiplying the trace of the
extrinsic curvature. The Einstein shear law therefore applies
to the background.

Write $p_\perp=H-s$, $\ell=H+2s$, and $\sigma^2=3s^2$, with
$\dot s=-3Hs$. The numerical solution has $s_b=1.77251\times10^{-6}$.
It matches $\sigma^2/\rho=0.01$ on the contracting entry to the
positive-profile $g=1$ surface at $\phi=-0.02039253$.
The relative Friedmann residual, normalized by the sum of
magnitudes of its terms, was below $2.6\times10^{-8}$.
The background is its own contracting solution. Only the incoming
shear fraction is matched to the earlier BigBounce calculations.

For a Fourier mode along the symmetry axis, keep
$h_{xx}=h_{yy}=a_\perp^2e^{2\zeta}$, fix $h_{zz}=a_\parallel^2$,
and write the lapse as $1+\alpha$. With
$b=\gamma\dot\phi^3$, $D=p_\perp-b/2$,
$F=1+f$, and $G=F-2Xf_X$, the longitudinal shift gives
$D\alpha=\dot\zeta+(p_\perp-\ell)\zeta$.
Away from $D=0$, the kinetic and gradient coefficients of $\zeta$
are

$$
\mathcal A=\frac{XK_X+2X^2K_{XX}+(2p_\perp+\ell)b+3b^2/4}{D^2},
\qquad
\mathcal C=\frac{1}{a_\parallel}\frac{d}{dt}\left(a_\parallel\frac{G}{D}\right)-F .
$$

The scalar characteristic speed squared is $\mathcal C/\mathcal A$.
The axial tensor principal kinetic coefficient is positive and its
speed squared is $F$. In the isotropic limit the scalar expressions
give the two coefficients in the published Eq. (4.1).
Codex/Astra independently derived the shift relation and both
coefficients from the ADM action on the Pro.

## Numerical screen

These are refined numerical minima over $-0.16\leq\phi\leq0.16$.
The calculation searches a 2,401-point grid and refines the detected
local minima. The sound-speed ratios below include their finite
numerator limits at $D=0$. The reduced action itself was eliminated
only where $D\ne 0$.

| Correction $f(X)$ | Isotropic minimum $c_s^2$ | 1% shear, axial minimum $c_s^2$ | 1% shear, maximum $c_T^2$ |
| --- | ---: | ---: | ---: |
| $0$ | −0.49898 | −0.49898 | 1.00000 |
| $5000X^2$ | −0.08617 | −0.07164 | 1.59840 |
| $2\times10^6X^3$ | 0.38452 | 0.43209 | 3.61854 |
| $300X^2+6\times10^5X^3$ | 0.00500 | 0.03054 | 1.82146 |

![Minimum scalar sound speed squared for four DHOST corrections in isotropic and axial sheared calculations.](dhost-axial-screen.png)

The quadratic correction would require a coefficient of at least
about 6,443 in the axial screen, compared with about 6,850 in the
isotropic reconstruction, to bring the sampled minimum gradient
numerator to zero. The limiting sample is near the unitary constraint
pole in both cases. The mixed example retains a small positive
margin and exhibits superluminal tensor characteristics relative
to the metric light cone.

At 1% shear, $D=0$ occurs at $\phi=0.00209096$. For the mixed case
the kinetic and gradient numerators obtained by multiplying by
$(2D)^2$ are positive there. Their ratio remains finite.
The lapse elimination becomes invalid at the zero, so the result
does not perform regular-gauge evolution across it. Oblique
scalar–tensor mixing, the effective-theory cutoff, and finite-mode
transfer also remain untested for this action.

## Reproduction

Run [axial_dhost.py](axial_dhost.py) with Python 3.12.12, NumPy
2.5.5, and SciPy 1.18.1 to regenerate the [receipt](result.json).
Matplotlib regenerates the plot.

    python3 -B axial_dhost.py > replay.json
    cmp result.json replay.json
    python3 -B plot_axial.py
