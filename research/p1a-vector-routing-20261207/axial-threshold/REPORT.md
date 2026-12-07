# An imposed axial field has a one-sided spectral threshold

A real, constant external spatial axial field of magnitude $b$ opens two
zero-energy nodes once $b$ exceeds the Dirac mass $m>0$. The spectral
transition in this continuum model is known from work on Lorentz-violating
Dirac fermions and Weyl semimetals. For the Paper 1A determinant, we compute
the nonanalytic contribution to the effective potential and isolate its sign
from the analytic terms that require UV matching.
[Grushin, 2012](https://arxiv.org/abs/1205.3722v3)

In the flat infinite-volume, zero-temperature calculation, the frequency
integral of minus the log determinant gives minus the sum of
$E_\pm=\sqrt{p_\perp^2+(\sqrt{p_z^2+m^2}\pm b)^2}$. The lower branch has
nodes at $p_\perp=0$, $p_z=\pm\sqrt{b^2-m^2}$ for $b>m$.
At $b=m$ its leading dispersion is linear in transverse momentum and
quadratic along the field.

Set $a=\sqrt{p_z^2+m^2}-b$. In a transverse disk of radius $Q>0$, the
contribution of the lower branch is
$-\{(Q^2+a^2)^{3/2}-|a|^3\}/(6\pi)$ before the longitudinal integral.
The analytic continuation from below threshold replaces $|a|^3$ by $a^3$.
Their difference has support only between the two nodes and can be
evaluated without subtracting large UV contributions. With
$\delta=b-m$ and $P=\sqrt{b^2-m^2}$ above threshold,

$$
\Delta f_{\rm sing}
  =\frac{1}{6\pi^2}\int_{-P}^P[b-\sqrt{m^2+p_z^2}]^3\,dp_z
  =\frac{16\sqrt{2m}}{105\pi^2}\,\delta^{7/2}
    [1+O(\delta/m)]\qquad(\delta\downarrow 0).
$$

The correction is zero below threshold. The positive coefficient comes from
the local touching point and applies to regulators that leave a neighborhood
of that point unchanged. The nonanalyticity appears in the fourth derivative.
It describes a spectrum under an imposed background. The calculation still
leaves the analytic auxiliary-field potential and the existence of a
self-consistent minimum to be determined.

![Longitudinal dispersion through the axial threshold and exact convergence to the seven-halves power](threshold.png)

Codex/Astra independently checked the sign, coefficient and normalization.
The replay integrates the exact supported correction for three masses and
seven offsets. At $\delta/m=10^{-6}$, the exact-to-leading ratio differs
from one by less than $2.8\times10^{-7}$.

[Replay code](check.py) · [Numerical convergence](result.json) ·
[Massive cutoff matching](../cutoff-matching/REPORT.md)
