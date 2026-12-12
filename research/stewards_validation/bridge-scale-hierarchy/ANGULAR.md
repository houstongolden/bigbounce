# Isolated scalar scattering in both angular channels

The [bridge audit](README.md) gives a scale comparison for the quadrupole partial wave. The frozen fixed-metric truncation also has an isotropic partial wave. This note computes both for the same P(X) sector and background. The frozen canonical scalar is $q=\sqrt{Z}\,\delta\phi$ with $v=\dot\phi$, $Z=P_X+2Bv^2$ and $x=c_s^2=P_X/Z$. The interaction terms are

$$
\mathcal L_3=\frac{Bv}{Z^{3/2}}\dot q\bigl[\dot q^2-(\nabla q)^2\bigr],\qquad
\mathcal L_4=\frac{B}{4Z^2}\bigl[\dot q^2-(\nabla q)^2\bigr]^2.
$$

For elastic centre-of-momentum scattering, let $K$ be the physical momentum magnitude and $\mu$ the scattering-angle cosine. In units of $2BK^4/Z^2$, the contact amplitude is $1+2x+3x^2+2\mu^2$. The $s$ exchange contributes $-(1-x)(1+3x)^2$. The $t$ and $u$ vertices vanish because the internal frequency is zero and the equal-magnitude external momenta carry opposite frequencies. At the forward and backward endpoints we take the continuous limit. The total tree amplitude is

$$
\mathcal M=\frac{2BK^4}{Z^2}(2\mu^2-3x+9x^3).
$$

Legendre projection gives $a_0/a_2=(5/4)(3x-1)^2(3x+2)$. The phase-space and identical-particle factors cancel in this ratio. No higher even partial wave remains at this order. Close to an oscillatory boundary, $x\to0^+$, so the isotropic coefficient is 2.5 times the quadrupole coefficient and its energy limit approaches $2.5^{-1/4}E_2\simeq0.795E_2$. At the two archived quadrupole crossings, the isotropic energy is about 0.798 and 0.797 times curvature respectively.

| Oscillatory branch | Isotropic energy equals curvature at field clock | Quadrupole energy equals curvature at field clock |
| --- | ---: | ---: |
| Before the gap | −0.02028704819 | −0.02028669983 |
| After the gap | 0.09272656790 | 0.09272556856 |

Both solvers and bridge widths reproduce the displayed values. On each branch the isotropic crossing lies about 29% farther from the boundary. The replay calculates the four-point vertex and all three exchange diagrams numerically, projects with Gauss–Legendre quadrature, and compares to the analytic expression over seven squared sound speeds. Codex Astra independently checked the expansion, exchange signs and projection.

The frozen calculation loses scale separation where its estimated energy approaches the curvature or coefficient-variation rates. These crossings diagnose where the approximation becomes unreliable. The full constrained scalar–metric amplitude and the physical EFT cutoff remain open.

## Reproduce

Use the same pinned archive directory as in the [bridge audit](README.md).

```sh
python -B angular.py /path/to/bianchi-dhost-axial > angular-receipt.json
```
