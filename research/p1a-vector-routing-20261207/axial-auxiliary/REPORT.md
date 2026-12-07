# The auxiliary contour and a bound on the real temporal axial mean field

Paper 1A adopts $\eta=(-,+,+,+)$ and the contact
$\mathcal L_{\mathrm{int}}=-C J_5^I J_{5I}$, with
$C=(3\kappa/16)\gamma^2/(1+\gamma^2)>0$. This calculation follows that
convention for Hermitian physical current components. The original minimal
contact is the $\alpha=0$ case of the Freidel–Minic–Takeuchi result.
[Paper 1A convention](https://github.com/houstongolden/bigbounce/blob/13ee4a99ed254544d4a3de51124e141c61f0a7c6/arxiv/paper1a_ech_nogo.tex#L1774) ·
[Paper 1A contact](https://github.com/houstongolden/bigbounce/blob/13ee4a99ed254544d4a3de51124e141c61f0a7c6/arxiv/paper1a_ech_nogo.tex#L1857) ·
[Freidel–Minic–Takeuchi, Eq. 23](https://arxiv.org/pdf/hep-th/0507253#page=6)

## Real temporal contour and imaginary spatial coupling

In a Hamiltonian Euclidean time slice, an interaction with no time
derivatives has weight $\exp(+\mathcal L_{\mathrm{int}})$, with a
positive time-volume factor absorbed in each Gaussian below. Expanding in
physical components gives the temporal weight $\exp[C(J_5^0)^2]$ and
spatial weight $\exp[-C|\mathbf J_5|^2]$. Their Gaussian identities are

$$
\begin{aligned}
e^{C(J_5^0)^2}&\propto \int_{\mathbb R}db\,
  e^{-b^2/(4C)+bJ_5^0},\\
e^{-C|\mathbf J_5|^2}&\propto \int_{\mathbb R^3}d^3u\,
  e^{-|\mathbf u|^2/(4C)+i\mathbf u\cdot\mathbf J_5}.
\end{aligned}
$$

Thus the physical spatial source of the real-background determinant is
$i\mathbf u$ on the original decoupling contour, up to the sign of the
coupling. Its real-axis spectral threshold remains a useful external-source
check. Applying that threshold or real-axis curvature to a dynamical spatial
saddle requires a justified contour deformation or complex-saddle analysis.
In the temporal channel the real variable $b$ directly gives the Hermitian
one-particle Hamiltonian $H_D-b\gamma^5$ and a positive tree curvature
$1/(2C)$.

## A sufficient stability criterion for any fixed Dirac mass

Projecting the Hamiltonian onto helicity blocks gives
$E_\pm=\sqrt{(p\pm b)^2+m^2}$. With the full Euclidean frequency line and a
sharp spatial momentum cutoff $\Lambda$, define the effective potential by

$$
U(b)-U(0)=\frac{b^2}{4C}
-N\int_0^\Lambda\frac{p^2\,dp}{2\pi^2}
\big[E_+(p)+E_-(p)-2\sqrt{p^2+m^2}\big],
$$

where $N$ counts identical Dirac copies in the determinant. This setup
treats $b$ as a static source in a Hamiltonian. An ordinary equilibrium
chemical potential requires a conserved charge, which the massive axial
charge lacks. [Ruggieri et al., 2020](https://arxiv.org/abs/2004.09393)

Let $L(b)$ be the positive log determinant increase in the integral for one
Dirac copy. Symmetrizing the two helicity branches gives, for $m>0$,

$$
0\le L''(b)=\frac{1}{2\pi^2}\int_{-\Lambda}^{\Lambda}
\frac{p^2 m^2\,dp}{[(p-b)^2+m^2]^{3/2}}
<\frac{\Lambda^2}{\pi^2}.
$$

The upper bound uses $p^2\le\Lambda^2$ and the unweighted integral $2$
on the entire line. Therefore $U$ is strictly convex, with unique
minimum $b=0$, if $2CN\Lambda^2/\pi^2<1$. With the manuscript's unreduced
$M_{\mathrm{Pl}}$, write $r=2CN\Lambda^2/(3\pi^2)$, or

$$
r=\frac{N}{\pi}\frac{\gamma^2}{1+\gamma^2}
  \left(\frac{\Lambda}{M_{\mathrm{Pl}}}\right)^2.
$$

The sufficient condition is $3r<1$. At $\Lambda=M_{\mathrm{Pl}}$ and
maximal Einstein–Cartan coupling it certifies $N=1$ for every fixed mass.
The same bound certifies $N=3$ below $\Lambda/M_{\mathrm{Pl}}=\sqrt{\pi/9}$
and $N=9$ below $\sqrt{\pi/27}$ at maximal coupling. A finite real
Immirzi parameter only weakens the contact magnitude.

## Exact massless limit and the cutoff test

For $m=0$ and $q=|b|$, $E_++E_-=2\max(p,q)$. The one-copy integral is

$$
L(q)=\frac{1}{\pi^2}
\begin{cases}
q^4/12,&q\le\Lambda,\\
q\Lambda^3/3-\Lambda^4/4,&q\ge\Lambda.
\end{cases}
$$

A nonzero stationary point inside the cutoff can occur only for $r>1$,
at $q=\Lambda/\sqrt r$. Its curvature is negative. The formal extension
above the cutoff has a minimum at $q=r\Lambda$ for $r>1$ and makes that
minimum lower than $b=0$ only for $r>3/2$. Such a minimum lies beyond
$\Lambda$ and cannot establish a phase in a cutoff-controlled EFT. At
$r=1$ the branches meet at a stationary point with no local minimum there.

At the stated maximal-coupling, cutoff-ceiling benchmarks, the exact
massless $N=1$ and $N=3$ cases have a unique zero minimum. The formal
$N=9$ minimum appears at $q/\Lambda=9/\pi\approx2.865$ beyond the cutoff.
The fixed-mass convexity condition and the exact massless result both
apply to a homogeneous temporal auxiliary field in this regulated
one-loop ansatz. They leave mixed or inhomogeneous condensates, exchange
terms, contour changes, and additional UV matching coefficients open.

![Massless temporal axial potential for one, three, and nine Dirac copies](temporal-potential.png)

## Verification

Codex/Astra independently reproduced the contour signs, the uniform bound
and the massless branches. The Pro replay solved 128 Hermitian
Hamiltonians and checked 84 massive cases by quadrature and finite
differences. Maximum absolute errors were $3.6\times10^{-15}$ for spectra,
$1.4\times10^{-17}$ for the massless integral and $1.9\times10^{-8}$ for the
massive curvatures at $\Lambda=1$. The JSON reproduced byte for byte.

[Replay](check.py) · [Numeric results](result.json) · [Figure code](plot.py)
