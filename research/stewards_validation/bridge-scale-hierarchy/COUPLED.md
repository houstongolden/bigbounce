# First coupled check at the isolated scattering crossings

Grok Bot independently rebuilt the fixed-metric contact and exchange calculation from the pinned bridge and quadrupole audit. Its isotropic crossings, −0.0202870482 and 0.0927265679, agree with the [local two-channel calculation](ANGULAR.md) to the displayed precision. At those crossings its third-harmonic momenta are 0.003753 and 0.002438 of the isotropic momentum threshold. These are independent checks inside the frozen truncation.

## Homogeneous lapse contribution

For a perturbative Hamiltonian write $R=p\dot q-L$ and let $w$ collect the velocities and algebraic constraint variables at fixed $q,p$. After setting $w$ to its linear solution, its second-order correction is $-R_{2,ww}^{-1}R_{3,w}$. The reduced fourth-order Hamiltonian is

$$
H_4=R_4-\frac12 R_{3,w}^{T}R_{2,ww}^{-1}R_{3,w},
$$

on an invertible constraint block. This term is additional to exchange by propagating modes. In the homogeneous lapse block sourced by an axial tensor pair, the Hessian is $-2C$ and the pair source is $T+GQ$ in the archived normalization. The corresponding contact term is $(T+GQ)^2/(4C)$.

At the two isotropic crossings for bridge half-width 0.01, $C$ is positive and the contact coefficient divided by $Q^2$ is $1.316\times10^7$ and $1.415\times10^6$ with $T=FQ$. The direct lapse elimination reproduces this coefficient across the 12 interior tests at the isotropic and quadrupole crossings, with maximum error $1.19\times10^{-13}$ in units of $1/C$. The four other tests fall in the width 0.02 bridge where the archived fixed-coefficient lapse solver does not apply. These are coefficients of one homogeneous constraint response in the archived normalization. They do not fix the strength of the on-shell amplitude.

## Coupled cutoff test

Use the same backgrounds near both oscillatory boundaries and evaluate the physical eigenmodes at the archived $K$ and $3K$. The quartic contact calculation needs the second-order constraint response. A calculation with only the linear auxiliary solution in the bare quartic density would omit the homogeneous effect measured here. Then add propagating scalar and tensor exchange and account for the separate homogeneous sector when an exchanged momentum vanishes.

For the sheared background the normalized elastic scattering operator acts jointly on physical channels and incident and outgoing angles. The isotropic limit should recover the diagonal partial waves. At nonzero shear, keep the angular off-diagonal elements and test convergence of the largest absolute real eigenvalue against angular resolution and harmonic truncation. The isotropic and quadrupole diagonal elements alone do not implement this bound. [Anisotropic elastic unitarity](https://arxiv.org/html/2505.07794#S2)

Present a coupled cutoff only inside a controlled local scattering window. Compare the inferred scale to curvature and coefficient-variation rates through a scan around each boundary, and report the mode amplitudes at $K$ and $3K$ separately. When no local scattering window exists, the computation supports a breakdown of that approximation. It leaves the physical cutoff undetermined.

## Principal frequency at the archived momenta

The source principal matrix supplies the three gradient speeds. Sampling 181 directions at each of 41 field clocks over a ±0.001 interval around each isotropic crossing, both integrators and both bridge widths gave positive squared speeds at the sampled points. The largest principal frequency at $3K$, divided by the curvature scale, was 0.0761 at the incoming crossing and 0.0529 at the outgoing crossing. Throughout the sampled intervals the ratio stayed below 0.336. The comparison takes local physical directions at a common momentum magnitude, with $K$ set by the archived axial benchmark at that clock.

The principal frequencies contain only the terms proportional to spatial momentum. At the archived momenta they give no local high-frequency hierarchy over curvature. A finite-wavelength response there requires the time-dependent constrained Hamiltonian, including its lower-order terms.

## Reproduce

Use the same pinned archive directory as the [bridge audit](README.md).

```sh
python -B homogeneous-contact.py /path/to/bianchi-dhost-axial > homogeneous-contact-receipt.json
python -B local-scattering-window.py /path/to/bianchi-dhost-axial > local-scattering-window-receipt.json
```
