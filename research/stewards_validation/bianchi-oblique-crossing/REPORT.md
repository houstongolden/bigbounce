# Oblique directions preserve the homogeneous Bianchi I crossing bound

For a positive-density constant-(w) fluid in diagonal Bianchi I with free
shear, the principal directions give the exact extrema of the geometric
crossing span over every fixed comoving direction. At (w=-0.0029), requiring
a factor of 2,000 in crossing scale before the shear-to-fluid ratio reaches
1% imposes an initial ratio no larger than (4.220	imes10^{-23}) when
the guarantee must hold for every shear orientation and direction.

## Crossing rule and bound

Take (a_i=a e^{eta_i}), normalize (eta_i(0)=0), put
(N=ln(a_{
m initial}/a)), and set
(r=sigma^2/(8pi G
ho)) with
(sigma^2=	frac12sum_idoteta_i^2).
The mean Hubble rate obeys (3H^2=8pi G
ho+sigma^2).
The fluid and free shear give (r'= lambda r), where
(lambda=3(1-w)) and primes are derivatives with respect to (N).
Write (eta_i=q_iF), with (q_i) fixed,
(sum_iq_i=0), (sum_iq_i^2=6), and
(F'=u=sqrt{r/(1+r)}). The Bianchi I wavevector norm and the
distinction from coupled perturbation evolution follow the standard
anisotropic metric treatment. [Agulló, Olmedo and Sreenath](https://www.mdpi.com/2227-7390/8/2/290) · [Pereira, Pitrou and Uzan](https://arxiv.org/abs/0707.0736)

For a fixed unit comoving direction (oldsymbol n), equate the
physical wave number to (|H|). The ratio of crossing thresholds is

[
R(oldsymbol n,N)=rac{a|H|}{a_0|H_0|}
 left[sum_i n_i^2 e^{-2q_iF}
ight]^{-1/2},
qquad
F=rac{2}{lambda}left[
 operatorname{asinh}sqrt r-operatorname{asinh}sqrt {r_0}
ight].
]

The sum is a convex combination of the three positive axis factors. It
lies between the smallest and largest factors, attaining the endpoints
on their principal axes. An oblique direction confined to a degenerate
extremal eigenspace also ties that endpoint. The logarithmic slope is
((1+3w)/2+(lambda/2)u^2+u,ar q), where (ar q) is the weighted
mean of (q_i) with weights proportional to (n_i^2 e^{-2q_iF}).
Since (|q_i|le 2), this is bounded below by
((1+3w)/2+(lambda/2)u^2-2u). In this case the bound is decreasing
on (0le ule sqrt{0.01/1.01}) and stays above 0.3115. Thus oblique
directions can neither exceed the axis extrema nor recross the
geometric threshold before this cap.

| Crossing condition | Largest initial shear-to-fluid ratio |
| --- | ---: |
| All shear orientations and comoving directions | (4.220	imes10^{-23}) |
| Mean scale factor and shear-corrected Hubble rate | (9.444	imes10^{-23}) |
| At least one shear orientation and comoving direction | (2.114	imes10^{-22}) |

The all-direction and any-direction bounds are attained by the
orientations that contain (q_i=-2) and (q_i=+2), respectively.

## How much of the directional sky meets the band?

At the intermediate value (r_0=10^{-22}), normalize angular measure
on the initial comoving unit sphere. The condition (Rge 2000) is
a quadratic inequality in the direction cosines. At each azimuth, it is
linear in (cos^2	heta). Integrate it exactly over (|cos	heta|),
then integrate over azimuth by midpoint quadrature.

| Fixed shear coefficients (q_i) | Fraction of initial solid angle |
| --- | ---: |
| ((-2,1,1)) | 49.66% |
| ((-1,-1,2)) | 34.56% |
| ((-sqrt3,0,sqrt3)) | 39.14% |

![Solid-angle fractions for the three tested shear shapes: 49.66%, 39.14%, and 34.56%.](oblique-crossing.png)

The fractions repeated to within (8	imes10^{-13}) when increasing the
azimuth grid from 16,384 to 65,536 cells for these three cases.
An independent integration by sampling 200,000 uniform directions per
shape agreed within 1.3 sampling standard errors in each case.
These fractions describe the geometric crossing rule. The uniform
initial-direction measure supplies a reproducible convention. It does
not predict a measured sky quadrupole, mode freeze-out or scalar power,
which require the perturbation system and a matching prescription
through the bounce.

A separate Codex/Astra reviewer on the Pro derived the arbitrary-direction
rule without the implementation. For \(q=(-1,-1,2)\), its closed-form
polar cut was \(|\cos\theta|\ge 0.65435236\), independently giving
34.564764% of solid angle. The reviewer also recovered the
principal-axis extrema and positive crossing slope.

Claude Code on the Pro used first-party OAuth and reported
`claude-sonnet-5-5` for a separate tool-free review. It reproduced
the convex-combination argument, monotonicity, and approximately 34.6%
for the fast axisymmetric case. Its written antiderivative omitted the
initial integration constant, which is required to impose the stated
normalization exactly. Its claim about interior extrema was too broad
when two axis factors are equal. The normalized formula and the
degeneracy qualification above address both points.

Reproduce the [numerical receipt](result.json) using the Python standard
library.

```sh
python3 -B oblique_crossing.py > replay.json
cmp result.json replay.json
python3 -B plot_crossing.py  # Matplotlib required for the figure
```
