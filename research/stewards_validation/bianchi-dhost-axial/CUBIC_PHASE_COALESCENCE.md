# Where two phase crossings merge

For the mode at 0.8 times the reference wavenumber, the two disappearing
crossings meet at an incoming phase of **153.323°** when **21.0008%** of
the inherited higher-order state is carried at the matching clock.
Below that fraction the map has three simple zeros in a half turn.
Above it the map has one. The other two sampled modes retain three
simple zeros throughout the tested interval.

![The phase locations of zeros over the inherited-state fraction. At the longest sampled wavelength two paths merge near 21%.](cubic-phase-coalescence.png)

## Interpolation at fixed linear wave

Start from the [matched linear wave study](CUBIC_PHASE_HISTORY.md).
Let $\lambda$ scale all inherited quadratic and cubic dynamical
coordinates at $\phi=-5.1$. The same local linear wave drives each run
and the constraints are recalculated. At $\lambda=0$ the higher-order
state is cleared. At $\lambda=1$ it is carried from the earlier launch.

The inherited contribution solves a linear inhomogeneous perturbative
system with the same forcing. Subtracting the two preparations leaves
homogeneous propagation. The outgoing cubic coefficient therefore
depends affinely on $\lambda$ at each phase. Write the binary cubic as
$C=aA^3+bA^2B+cAB^2+dB^3$ with $A=\cos\theta$ and $B=\sin\theta$.
Each coefficient is affine in $\lambda$.

The projective cubic discriminant is
$b^2c^2-4ac^3-4b^3d-27a^2d^2+18abcd$. Its degree is at most four in
$\lambda$. A positive discriminant yields three real simple roots and
a negative one yields one. The vertical-axis coefficient $d$ stays
nonzero in the tested range. In the figure the reference mode has a
root that wraps through the 0°/180° phase boundary. That is a single
continuing root on the half-turn phase circle.

## Direct and independent checks

At the longer-mode transition the angular and fraction derivatives
satisfy $C=C_\theta=0$ with $C_{\theta\theta}\ne0$ and
$\partial_\lambda C\ne0$. The predicted half separation of the root
pair approaches $0.784186\sqrt{\lambda_*-\lambda}$ radians. At an
offset of $10^{-5}$ the measured ratio was 0.784179.

At the predicted merger angle, full DOP853 integrations at
$\lambda_* - 0.001$, $\lambda_*$ and $\lambda_* + 0.001$ yielded
approximately $+4.74833$, $2.36\times10^{-8}$ and $-4.74833$
in the normalized outgoing coefficient. Repeating the discriminant
calculation using the independently integrated LSODA endpoint maps
changed the estimated fraction by about $4\times10^{-9}$. Codex Astra
independently checked the discriminant and root-splitting derivation.

This locates a transition in the specified classical preparation
family at three sampled wavenumbers. The interpolation is a controlled
scaling of initial data. A physical distribution of the inherited
state and an observable signal remain open.

## Replay

Use the environment pinned in the
[cubic transport report](CUBIC_EXTERIOR_TRANSFER.md).
```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_phase_coalescence.py > coalescence-replay.json
cmp cubic-phase-coalescence.json coalescence-replay.json
python -B plot_cubic_phase_coalescence.py
```
