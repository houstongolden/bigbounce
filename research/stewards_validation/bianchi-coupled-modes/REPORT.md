# Strong directional power with weak scalar–tensor mixing in Bianchi I

The pre-bounce scalar power anisotropy survives a coupled
Einstein–scalar calculation on the same contraction as the
[crossing](https://github.com/houstongolden/bigbounce/pull/12) and
[spectator](https://github.com/houstongolden/bigbounce/pull/13) tests.
At the longest tested wavelength, the canonical scalar power ratio
relative to the matched isotropic reference is 1.211 across the
shear axis and 0.663 along it. The mode-mixing term changes scalar
power by at most $2.56\times10^{-5}$ across the sampled
directions and wavelengths.

| Final $K_f/h_{\mathrm{iso},f}$ | Scalar ratio across axis | Scalar ratio along axis | Scalar quadrupole / monopole | Largest scalar power change when mixing is removed |
| ---: | ---: | ---: | ---: | ---: |
| 0.05 | 1.21118 | 0.66264 | −0.39117 | 0.00216% |
| 0.10 | 1.20488 | 0.67141 | −0.38040 | 0.00221% |
| 0.25 | 1.16900 | 0.72200 | −0.31852 | 0.00243% |
| 0.50 | 1.10217 | 0.81875 | −0.20136 | 0.00255% |

![Directional scalar power shifts and normalized scalar–tensor correlation for four wavelengths.](coupled-modes.png)

These are equal-final-physical-wavelength comparisons, using the same
fluid density and final mean scale factor in the isotropic comparator.
The final angular average of $Q$ power is approximately 0.987–0.988
times the isotropic power. At 45 degrees the normalized correlation
with the even tensor polarization has magnitude 0.684–0.737%, with
the sign set by the stated polarization basis. It is zero along
the symmetry axis.

## Canonical equations

Use the canonical dominant scalar action specified in the
[spectator report](https://github.com/houstongolden/bigbounce/pull/13).
The background has $w=-0.0029$, initial shear-to-density ratio $10^{-22}$,
final ratio 0.01, and shear shape $(-1,-1,2)$. Take
$N=\ln(a_0/a)$ and $D=a\lvert H\rvert$, so
$d/d\eta=D\,d/dN$ and $\mathcal H=-D$. The variable is
$U=(aQ,\mu_+,\mu_\times)$ with the normalization of
[Pereira, Pitrou and Uzan, Eqs. 4.1 and 4.9–4.13](https://arxiv.org/pdf/0707.0736#page=18).
Their reduction includes the vector constraints. With a meridional
first polarization, the odd tensor decouples, while the scalar and
even tensor evolve as a coupled two-mode system.

Solve the three columns of the positive-frequency mode matrix with
leading adiabatic data. At the initial slice, each diagonal mode
has amplitude $(2k)^{-1/2}$ and logarithmic $N$ derivative
$\sigma_\parallel/(2D)-ik/D$ for the conformal norm $k=aK$.
For each final physical direction use conserved covector components
$k_i=a_{i,f}K_f\hat d_i$. At the endpoint, read the power and
cross-power from $UU^\dagger$. The angular multipoles are integrated
in the final orthonormal frame.

## Why the mixing is weak in this background

Let $r$ be the shear-to-density ratio, $u=\sqrt{r/(1+r)}$,
$m=\cos^2\theta$ for the instantaneous wavevector,
$\lambda=3(1-w)$, and $f=(d\varphi/dN)/M_{\rm Pl}$. Then the
normalized conformal shear projections are $s=u(3m-1)$ and
$t=3u(1-m)/\sqrt2$. Put $b=-2-s$ and use a subscript $N$ for
the contraction e-fold derivative. The off-diagonal coefficient
in units of $D^2$ is

$$
\mathcal C
=\left(\partial_N+\frac{D_N}{D}-2\right)
  \frac{2ft}{b}
=\frac{2ft}{b}\left[-\frac{\lambda u^2}{2}
                    +6um+\frac{s_N}{b}\right].
$$

The constant-$w$ trajectory cancels the nominal term of order $u$.
At fixed instantaneous angle the leading coefficient is

$$
\lim_{r\to0}\frac{\mathcal C}{r}
=-\frac{3}{\sqrt2}\sqrt{3(1+w)}(1-m)
 \left[6m-\frac{\lambda}{4}(3m-1)\right].
$$

At $m=1/2$ the limit is −4.81344036. Direct pump evaluation at
$r=10^{-14}$ gives −4.81344040. The weaker mode mixing is specific
to the selected background and reduced equations. It coexists with
substantially different diagonal power in the sampled directions.
The mixing-removal test sets the off-diagonal term to zero and
retains the same background, directional frequencies, diagonal
pumps and initial state.

## Verification and scope

An independent Codex/Astra audit on the Pro checked the equation
mapping, shear sign, canonical normalization, odd tensor pump
and axial and isotropic limits. Claude Code Sonnet 5.5, using first-party
OAuth on the Pro, independently derived the cancellation, the general
leading coefficient, and the value −4.81 at 45 degrees.
Finite-differencing the conformal
primitives checked 768 direction/time cases, with a maximum
dimensionless pump error of $1.70\times10^{-8}$. The isotropic
solver agrees with an exact finite-initial-state Hankel solution.
The numerical run checks the canonical Wronskian, axial tensor
degeneracy, and reflection symmetry. The receipt includes
tolerance and starting-slice sensitivity for the reported powers
and cross-correlations. Changing the start by two contraction e-folds
changed the mixing-only power diagnostic by at most $1.51\times10^{-11}$
in absolute fractional units. The 96-node angular quadrupoles in the
table differ from the 12-node values by at most $4.28\times10^{-6}$.
[Angular quadrature receipt](angular-check.json)

In uniform-field gauge, the scalar spatial-curvature coefficient is
proportional to $Q/f$. Its anisotropy multipoles relative to the
monopole are the same at this fixed endpoint. A physical bounce
action, mode matching through the bounce, post-bounce evolution
and a comparison to observable spectra remain open. The calculation
covers one homogeneous history and one axisymmetric shear shape.

## Reproduction

On the Pro, use Python 3.12.12, NumPy 2.5.5 and SciPy 1.18.1.
Matplotlib regenerates the plot.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B coupled_modes.py > replay.json
    cmp result.json replay.json
    python3 -B verify_pumps.py
    python3 -B verify_angular.py > angular-replay.json
    cmp angular-check.json angular-replay.json
    python3 -B plot_modes.py

The [full receipt](result.json) includes the polarization spectra,
cross-power coefficients, and numerical diagnostics.
