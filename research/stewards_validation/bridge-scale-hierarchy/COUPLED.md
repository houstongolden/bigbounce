# First coupled check at the isolated scattering crossings

Grok Bot independently rebuilt the fixed-metric contact and exchange calculation from the pinned bridge and quadrupole audit. Its isotropic crossings, −0.0202870482 and 0.0927265679, agree with the [local two-channel calculation](ANGULAR.md) to the displayed precision. At those crossings its third-harmonic momenta are 0.003753 and 0.002438 of the isotropic momentum threshold. These are independent checks inside the frozen truncation.

## Homogeneous lapse contribution

For a perturbative Hamiltonian write $R=p\dot q-L$ and let $w$ collect the velocities and algebraic constraint variables at fixed $q,p$. After setting $w$ to its linear solution, its second-order correction is $-R_{2,ww}^{-1}R_{3,w}$. The reduced fourth-order Hamiltonian is

$$
H_4=R_4-\frac12 R_{3,w}^{T}R_{2,ww}^{-1}R_{3,w},
$$

on an invertible constraint block. This term is additional to exchange by propagating modes. In the homogeneous lapse block sourced by an axial tensor pair, the Hessian is $-2C$ and the pair source is $T+GQ$ in the archived normalization. The corresponding contact term is $(T+GQ)^2/(4C)$.

At the two isotropic crossings for bridge half-width 0.01, $C$ is positive and the contact coefficient divided by $Q^2$ is $1.316\times10^7$ and $1.415\times10^6$ with $T=FQ$. The direct lapse elimination reproduces this coefficient across the 12 interior tests at the isotropic and quadrupole crossings, with maximum error $1.19\times10^{-13}$ in units of $1/C$. The four other tests fall in the width 0.02 bridge and require a lapse solver with varying coefficients. The on-shell amplitude still requires the other constraint blocks and propagating exchanges.

## Coupled cutoff test

Use the same backgrounds near both oscillatory boundaries and evaluate the physical eigenmodes at the archived $K$ and $3K$. Include the second-order constraint response alongside the bare quartic density. Add propagating scalar and tensor exchange and account for the separate homogeneous sector when an exchanged momentum vanishes.

For the sheared background the normalized elastic scattering operator acts jointly on physical channels and incident and outgoing angles. The isotropic limit should recover the diagonal partial waves. At nonzero shear, impose the bound on the full angular matrix and test convergence of the largest absolute real eigenvalue against angular resolution and harmonic truncation. [Anisotropic elastic unitarity](https://arxiv.org/html/2505.07794#S2)

Present a coupled cutoff only inside a controlled local scattering window. Compare the inferred scale to curvature and coefficient-variation rates through a scan around each boundary, and report the mode amplitudes at $K$ and $3K$ separately. When no local scattering window exists, the computation supports a breakdown of that approximation. It leaves the physical cutoff undetermined.

## Principal frequency at the archived momenta

The source principal matrix supplies the three gradient speeds. Sampling 181 directions at each of 41 field clocks over a ±0.001 interval around each isotropic crossing, both integrators and both bridge widths gave positive squared speeds at the sampled points. The largest principal frequency at $3K$, divided by the curvature scale, was 0.0761 at the incoming crossing and 0.0529 at the outgoing crossing. Throughout the sampled intervals the ratio stayed below 0.336. The comparison takes local physical directions at a common momentum magnitude, with $K$ set by the archived axial benchmark at that clock.

![The fastest sampled principal frequency at the third harmonic stays below the background curvature scale around both isolated scalar crossings.](local-scattering-window.png)

The principal frequencies come from the gradient terms. At the archived momenta they stay below curvature throughout the sampled intervals. A finite-wavelength response there requires the time-dependent constrained Hamiltonian, including its lower-order terms.

## Finite-window response for a specified tensor preparation

Evolve the full constrained quadratic system through each ±0.001 field-clock
window. The comoving vector is fixed so its physical magnitude is the
archived $K$ or $3K$ and its angle is 45° at the central clock. Start with
unit even-tensor displacement, zero scalar and odd-tensor displacement, and
zero endpoint-shifted momenta. Measure the exit scalar metric coordinate
in the archived gauge and normalization.

| Window | Exit scalar coordinate at $K$ | Exit scalar coordinate at $3K$ |
| --- | ---: | ---: |
| Incoming crossing | −3.76755 × 10⁻⁷ | −3.76755 × 10⁻⁷ |
| Outgoing crossing | −1.09398 × 10⁻⁷ | −1.09398 × 10⁻⁷ |

Both bridge widths reproduce these rounded values. Comparing the two
integrators and two step ceilings changes the result by at most
3.23 × 10⁻¹⁵ absolute. The axial control is within 2.6 × 10⁻²¹ of zero.
The maximum odd-to-even transfer is 4.4 × 10⁻¹⁴, and the maximum
symplectic defect is 1.2 × 10⁻¹⁵. The finite-window coordinate response
is numerically resolved for this preparation. Differences between $K$ and
$3K$ are below the numerical spread.

## Intrinsic curvature on the field-clock slice

The same linear solution determines the intrinsic Ricci scalar of the
$\phi=\mathrm{const}$ hypersurface. In the background orthonormal frame
the linear metric amplitude is $h_{ij}^{(1)}=2Q_{ij}$ in the archived
metric convention. For the exit physical wavevector $K n_i$, the spatial
Fourier coefficient is

$$
\frac{\delta R^{(3)}_\phi}{K^2}
= (\delta^{ij}-n^i n^j)h^{(1)}_{ij}
=4\zeta.
$$

The contraction annihilates a longitudinal metric displacement
$n_i\xi_j+n_j\xi_i$ and both transverse trace-free polarizations.
The field labels the hypersurface independently of the choice of time
coordinate, and its background intrinsic curvature vanishes on every
slice. The first-order curvature is coordinate invariant when evaluated
on the same field-clock slice. The incoming tensor and its momentum
still use the specified polarization frame and endpoint preparation.

Dividing by the exit physical wavenumber squared gives
$-1.50702\times10^{-6}$ for the incoming-crossing window and
$-4.37593\times10^{-7}$ for the outgoing-crossing window per unit of the
prepared incoming tensor amplitude. These numbers follow from the
archived transfer receipt by multiplication by four. The unnormalized
curvature carries the factor $K^2$. The nonlinear cutoff and propagation
to a later epoch remain open.

## Shear and lapse at the $P_X=0$ roots

An independent Grok Bot replay applied block constraint elimination and
a fourth-order Magnus integrator to the pinned archived ADM matrix. It
reported agreement within $2\times10^{-16}$ absolute for the
finite-window values above. It also identified the dependence on the
initial momentum prescription. The following check uses the two nearby
$P_X=0$ roots, which are distinct from the energy–curvature crossings.

The archived longitudinal shift equation gives the scalar field-clock rate
for unit even-tensor displacement and vanishing scalar displacement:

$$
\left.\frac{d\zeta}{d\phi}\right|_{\mathrm{entry}}
=\frac{-\delta+D\alpha}{\dot\phi},\qquad
\delta=\frac{3s}{2}\sin^2\theta,\quad
D=\frac{H_{ee}+H_{ff}-b}{2}.
$$

Here $s$ is the archived shear parameter, $\theta$ is measured from the
symmetry axis, and $\alpha$ is the lapse perturbation. The explicit
shear term scales with $\sin^2\theta$. The lapse term follows from the
chosen momenta and the constrained system.
At the two centers the shear term divided by $\sin^2\theta$
agrees across 15° through 90° to $2.73\times10^{-17}$ absolute.

| Root | Total rate at 45° | Shear term | Lapse term |
| --- | ---: | ---: | ---: |
| Incoming | −1.18252 × 10⁻⁴ | −1.19402 × 10⁻⁴ | +1.14939 × 10⁻⁶ |
| Outgoing | −5.71368 × 10⁻⁵ | −6.84031 × 10⁻⁵ | +1.12663 × 10⁻⁵ |

The 41-clock scan through each root agrees with the longitudinal shift
identity to $6.55\times10^{-18}$ absolute. Comparing $K$ and $3K$ changes
the sampled local rate by at most $2.23\times10^{-13}$ fractionally. At
each center and both window edges, we use linear extrapolation of the
finite-window response divided by the field interval at three decreasing
half-widths. The finer pair agrees with the instantaneous rate within
0.014%, and the two extrapolations differ by less than 0.040% of that
rate. Changing the preparation from zero
shifted momenta to zero raw momenta changes the finite-window response
at the two roots by 1.37% and 19.0%, respectively. These are distinct
initial states. The measured geometric response arises predominantly
from the ordinary shear term with a smaller lapse contribution. The
scan supplies no evidence of a momentum-dependent effect at these roots.

![The shear term dominates the local scalar rate around both roots. The lapse correction is small near the incoming center and offsets part of the shear rate near the outgoing center.](crossing-shear.png)

## Reproduce

Use the same pinned archive directory as the [bridge audit](README.md).

```sh
python -B homogeneous-contact.py /path/to/bianchi-dhost-axial > homogeneous-contact-receipt.json
python -B local-scattering-window.py /path/to/bianchi-dhost-axial > local-scattering-window-receipt.json
python -B plot-local-window.py
python -B finite-window-mixing.py /path/to/bianchi-dhost-axial > finite-window-mixing-receipt.json
python -B crossing-shear.py /path/to/bianchi-dhost-axial > crossing-shear-receipt.json
python -B plot-crossing-shear.py
```
