# Shear widens the unstable phase of a reconstructed scalar bounce

A smooth volume bounce can satisfy the background Einstein and scalar
equations while its short-wavelength scalar modes are gradient unstable.
In this explicit two-derivative $P(X,\phi)$ reconstruction, setting the
incoming shear to 1% of the scalar density widens the unstable interval
from $2T$ to $3.47767T$. The strongest integrated short-wavelength
instability occurs **28.65° from the shear axis** in the physical
orthonormal frame at the bounce.

## Background and action

Set the reduced Planck mass and bounce time $T$ to one in the
calculation. Use diagonal, spatially flat Bianchi I with
$a(t)=(1+t^2)^p$, $p=1/[3(1+w_\infty)]$, and $w_\infty=-0.0029$.
The shear satisfies $\sigma^2=S_ba^{-6}$, where
$\sigma^2=\tfrac12\sum_i\dot\beta_i^2$. Fix its coefficient by
$\sigma^2/\rho=0.01$ at $t=-10$. This gives $S_b=1.36395111$ and
uses the near-dust asymptotic index and incoming shear fraction of the
pre-bounce study. The effective equation of state at the incoming
slice is $p_{\rm bg}/\rho=-0.02299971$. Matching to the exact
constant-$w$ trajectory would require an additional transition.

The flat Bianchi I constraint and Raychaudhuri equation fix

$$
\rho=3H^2-\sigma^2,\qquad
p_{\rm bg}=-2\dot H-3H^2-\sigma^2,\qquad
A\equiv\rho+p_{\rm bg}=-2(\dot H+\sigma^2).
$$

For $X=-g^{\mu\nu}\partial_\mu\phi\partial_\nu\phi/2$ and the
solution $\phi=t$, define a local action around $X_0=1/2$,

$$
P(X,\phi)=p_{\rm bg}(\phi)+A(\phi)(X-X_0)
 +\tfrac12[\mathcal K(\phi)-A(\phi)](X-X_0)^2,
\qquad
\mathcal K=2\sqrt{(\dot H+\sigma^2)^2+
      [\epsilon\,2p/(1+t^2)^2]^2}.
$$

Take $\epsilon=0.05$. On the solution, $2XP_X-P=\rho$ and the
scalar equation becomes $\dot\rho+3H(\rho+p_{\rm bg})=0$,
including at $H=0$. The residual in the numerical check was
below $7\times10^{-16}$ on the 4,097-point window. At the
bounce, the shearing solution requires negative scalar energy
density $\rho_b=-S_b$.

The principal kinetic coefficient is $\mathcal K=P_X+2XP_{XX}>0$.
The gradient coefficient is $P_X=A$, so
$c_s^2=A/\mathcal K=-0.999865$ at the shearing bounce.
Positive kinetic energy and positive gradient energy are incompatible
in this action during $\dot H>0$. Shear also makes $A$ negative
over part of the neighboring interval. Its unique positive zero
satisfies $t^2-1=[S_b/(2p)](1+t^2)^{2-6p}$ and occurs at
$t=1.738833$. The isotropic zero is at $t=1$.
This is an explicit instance of the established two-derivative
k-essence obstruction. [General background conditions for K-bounce and adiabaticity](https://link.springer.com/article/10.1140/epjc/s10052-017-4698-8)

## Angular structure of the short-wavelength instability

Use the axisymmetric shear shape $q=(-1,-1,2)$ and write the
anisotropies relative to the bounce as $q_i F(t)$, where
$F(t)=\sqrt{S_b/3}\int_0^t a^{-3}(s)\,ds$. If $K_b$ is the
physical wavenumber at the bounce and $m=\cos^2\theta$ in that
frame, the dimensionless coefficient of the leading growing
exponent $K_bT\,I(m)$ is

$$
I(m)=\int_{A<0}\frac{\sqrt{-A/\mathcal K}}{a}
       \sqrt{(1-m)e^{2F}+me^{-4F}}\,d(t/T).
$$

| Bounce-frame direction | $I$ with shear | $I$ in the isotropic control |
| --- | ---: | ---: |
| Transverse, 90° | 3.17360 | 1.81066 |
| Oblique, 45° | 4.26682 | 1.81066 |
| Axial, 0° | 4.19871 | 1.81066 |
| Maximum, 28.65° | 4.38695 | 1.81066 |

![Shear extends the interval with negative sound speed squared. The integrated high-frequency growth coefficient peaks off-axis.](px-gradient-bounce.png)

The angular integral is strictly concave in $m$ for nonzero shear.
For a symmetric instability window with even weight and odd $F$,
$I'(0)>0$ follows from $\cosh(5F)>\cosh(F)$, and $I'(1)<0$
from $\cosh(2F)<\cosh(4F)$. The maximum is uniquely interior.
In the weak-shear limit, the angle-dependent coefficient of $F^2$
is $1/2+6m-9m^2/2$, whose maximum is $m=2/3$, or 35.264°.
The angular variation itself vanishes in that limit. The
[receipt](result.json) includes a weak-shear sweep and repeats
with $\epsilon=0.02$ and 0.10. The optimum remains between
28.63° and 28.68° across the tested kinetic choices at 1%
incoming shear.

## Verification and scope

Codex/Astra on the Pro independently reconstructed the stress and
field equation and recovered the instability interval. Claude Code
Sonnet 5.5 on the Pro, using first-party OAuth, independently
derived the strict concavity and both endpoint signs. The solve
checks the background residual, gradient sign, separate isotropic
control, integration tolerance, and the angular extremum against
a 129-point grid.

The growth coefficient is the leading short-wavelength eikonal
integral. A finite-mode transfer calculation depends on turning-point
matching, initial data and the validity of the action up to the
mode's physical frequency. This action fails the positive-gradient
gate and does not supply a stable transfer of the
[coupled pre-bounce modes](https://github.com/houstongolden/bigbounce/pull/14).
Higher-derivative constructions change the perturbation equations
and require their own stability and cutoff checks.
[DHOST Bounce](https://arxiv.org/abs/2002.08269)

## Reproduction

The [solver](px_bounce.py) generates the [receipt](result.json)
using Python 3.12.12 and SciPy 1.18.1 on the Pro. Matplotlib
generates the plot directly from the receipt.

    python3 -B px_bounce.py > replay.json
    cmp result.json replay.json
    python3 -B plot_bounce.py
