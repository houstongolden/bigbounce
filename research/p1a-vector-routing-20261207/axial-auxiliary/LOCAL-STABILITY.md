# Temporal curvature at zero can change sign for nine massive copies

The [temporal-axis calculation](REPORT.md) used a sufficient uniform
curvature bound for every field magnitude. A different question is whether
the origin itself is locally stable. At zero field and fixed mass $m>0$,
write $a=m/\Lambda$, and define

$$
F(a)=a^2\left[\operatorname{arsinh}(1/a)-(1+a^2)^{-1/2}\right],
\qquad
U''(0)=\frac{1}{2C}-\frac{N\Lambda^2}{\pi^2}F(a).
$$

Optimizing the radial kernel
$m^2/(p^2+m^2)^{3/2}$ at each $p>0$ bounds it above by
$2/(3\sqrt3\,p)$. Integrating gives $F(a)\le1/(3\sqrt3)$.
At the maximal contact and unreduced Planck cutoff this certifies positive
curvature at zero for one and three copies at any fixed mass.

## Nine-copy boundary

Set $x=1/a$. The derivative of
$[\operatorname{arsinh}x-x/\sqrt{1+x^2}]/x^2$ has the sign of

$$
B(x)=\frac{x^3}{(1+x^2)^{3/2}}-
2\left[\operatorname{arsinh}x-\frac{x}{\sqrt{1+x^2}}\right].
$$

Its derivative is $x^2(1-2x^2)/(1+x^2)^{5/2}$. Since $B(0)=0$, $B$
first increases and then decreases to minus infinity. This proves a
single maximum of $F$. At the ceiling with nine copies, the sign
changes when $F(a)=\pi/27$. The two roots are
$a=0.4053509689$ and $2.5049921259$ to the precision shown. The
curvature is negative between them. For example,
$m=\Lambda/2$ gives $U''(0)/\Lambda^2=-0.0191011798$.

The upper root lies beyond the mass cutoff and is a formal feature
of this regulator. The negative curvature example at
$m=\Lambda/2$ is within the stated mass range. It is still a fixed
mass, homogeneous, bare-coupling calculation at the cutoff ceiling.
It does not locate or stabilize a nonzero stationary point inside
the EFT range, does not make the mass a self-consistent dynamical
variable, and does not fix the additional UV matching terms.

## Native Claude Code review

First-party Claude Code on the Pro served Sonnet 5.5 through the signed-in
OAuth session. It independently matched the real temporal and imaginary
spatial couplings, the massless stationary locations and the sign of the
spatial-axis inequalities. It wrote both the tree and loop terms with
twice the normalization used for one Dirac determinant here. That common
factor preserves stationary locations and sign but changes reported
potential magnitudes. We retained the explicit helicity-mode normalization
and recomputed the local sign interval. Its less precise upper estimate
was not used. The independent numerical route in this replay integrated
the original radial kernel at both roots and at six control masses.

[Replay script](local-stability.py) · [Numeric results](local-stability.json)
