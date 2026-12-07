# A global bound on the original homogeneous spatial auxiliary axis

The Paper 1A contact fixes an imaginary physical spatial source
$\mathbf b=i\mathbf u$ for a real Gaussian variable $\mathbf u$.
The temporal auxiliary field is held at zero here. In a fixed canonical
Euclidean four-ball the potential along this homogeneous spatial axis
has a unique global minimum at zero if
$NC\Lambda^2<2\pi^2$. This is sufficient for one and three identical Dirac
copies at the manuscript's cutoff ceiling, for any fixed mass. The exact
massless determinant strengthens the inequality enough to cover nine
copies as well. [Auxiliary signs and temporal control](../axial-auxiliary/REPORT.md)

## Uniform bound for any fixed mass

Write $s=p^2+m^2$, $u=|\mathbf u|$, and $p_\parallel$ for momentum along
the spatial axis. The polynomial determinant continues to

$$
D_A(p,iu)=(s-u^2)^2+4u^2(m^2+p_\parallel^2)\le(s+u^2)^2.
$$

This determinant is positive for $m>0$. At $m=0$, the possible zeros
$p^2=u^2$ and $p_\parallel=0$ have an integrable logarithm. With
$L=\int_{|p|\le\Lambda}d^4p\,(2\pi)^{-4}\log[D_A(p,iu)/s^2]$, applying
$\log(1+x)\le x$ gives

$$
L(u)\le 2u^2\int_{|p|\le\Lambda}
  \frac{d^4p}{(2\pi)^4}\frac{1}{p^2+m^2}
\le \frac{\Lambda^2 u^2}{8\pi^2}.
$$

The per-species log determinant enters the potential with a minus sign.
Thus $U(u)-U(0)\ge u^2[1/(4C)-N\Lambda^2/(8\pi^2)]$. Taking the maximal
$C=3\pi/(2M_{\mathrm{Pl}}^2)$ with the unreduced Planck mass, this
certifies $N(\Lambda/M_{\mathrm{Pl}})^2<4\pi/3$. A finite real
Immirzi parameter multiplies the left side by
$\gamma^2/(1+\gamma^2)$.

## Exact massless integral

For $p=|p|$, the $S^3$ angular average of the log determinant ratio is
$4\log[\max(p,u)/p]-[\min(p,u)/\max(p,u)]^2$. This follows by factoring
the complex shifted quadratic as
$1+2ix\cos\theta-x^2=(1+ix e^{i\theta})(1+ix e^{-i\theta})$,
where $x=\min(p,u)/\max(p,u)$, and retaining the second cosine harmonic
under the $\sin^2\theta$ weight. Taking the real logarithm after combining
the two conjugate factors keeps the determinant positive. The limit at
$p=u$ follows from the integrable angular logarithm.

Let $t=(u/\Lambda)^2$. Radial integration yields

$$
\frac{16\pi^2 L(u)}{\Lambda^2 u^2}
=
\begin{cases}
-1+7t/6,&0<t\le 1,\\
(\log t)/t+1/(2t)-1/(3t^2),&t\ge 1.
\end{cases}
$$

The inner branch is at most $1/6$. On the outer branch,
$(\log t)/t\le1/e$ and $1/(2t)-1/(3t^2)\le3/16$.
The resulting uniform sufficient condition at maximal coupling is

$$
N\left(\frac{\Lambda}{M_{\mathrm{Pl}}}\right)^2
<\frac{8\pi}{3(1/e+3/16)}\approx15.084.
$$

For nine massless Dirac copies at $\Lambda=M_{\mathrm{Pl}}$ the loop
increase is bounded above by about 59.7% of the Gaussian cost. This
provides an energy inequality for the original axis of this regulated
one-loop potential. It leaves mixed temporal and spatial fields,
inhomogeneous modes, additional matching terms and other complex
saddles unresolved.

## Verification

Codex/Astra independently reproduced both inequalities and the exact
massless branches. The Pro replay checked 128 positive massive
determinants against the pointwise bound and integrated the massless
angular and radial kernels at 14 field magnitudes. The largest absolute
error was $3.2\times10^{-13}$ at $\Lambda=1$. The numeric result replayed
byte for byte.

[Replay script](check.py) · [Numeric results](result.json)
