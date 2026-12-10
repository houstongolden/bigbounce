# Where the outgoing harmonic changes sign

The outgoing third-harmonic coefficient crosses zero three times per
half turn of the incoming classical phase at each of the three tested
launch clocks. Across these finite-clock preparations, two crossings
remain around 47° and 138°. The crossing near the displacement axis
appears on either side of it across the three trials. The phase is defined locally
at each launch clock.

![Three panels show the signed cubic coefficient and all nine zero crossings. Each panel has its own vertical scale.](cubic-phase-map.png)

| Launch field clock | Crossing 1 | Crossing 2 | Crossing 3 |
| ---: | ---: | ---: | ---: |
| −5.5 | 0.387° | 46.576° | 137.723° |
| −5.1 | 47.507° | 137.656° | 174.291° |
| −4.7 | 47.636° | 139.162° | 173.096° |

## Cubic dependence on preparation

The dimensionless local linear quadratures are $A=\cos\theta$ and
$B=\sin\theta$. The actual canonical momentum coordinate is
$P=B V_i\sqrt{F_i}K_i/P_{\rm unit}$. All higher-order dynamical
coordinates are zero initially. Fix the comoving wavenumber and
smooth bridge half-width from the
[controlled restart calculation](CUBIC_PREPARATION_CONTROLS.md).

For fixed propagation coefficients, the second-order source is quadratic
in $A,B$. The third-order tensor source is the product of a linear wave
and the second-order response. The exit projection has the same degree.
Consequently the coefficient is $aA^3+bA^2B+cAB^2+dB^3$ within this
truncation. Recover the four coefficients from the direct solutions at
$0,\pi/2,+\pi/4,-\pi/4$. For example, if $u_\pm$ is $2\sqrt2$ times the
coefficient at $\pm\pi/4$, then $b=(u_+-u_-)/2-d$ and
$c=(u_++u_-)/2-a$.

The zero condition away from the vertical axis is
$a+bt+ct^2+dt^3=0$, where $t=\tan\theta$. The vertical-axis coefficient
$d$ is nonzero in each trial. Every root in the table changes sign in
direct integration at points 0.01 radians to either side. The maximum
absolute coefficient residual at a predicted root was $2.51\times10^{-7}$
in DOP853. LSODA recovered both signs around all nine roots with a
maximum absolute residual of 2.30 × 10⁻⁴ at the predicted zeros. Twelve
nonfit phases agreed with the cubic values to
$7.47\times10^{-7}$ absolute. One of those phases at each clock is the
antipode of another checked phase.

The response reverses at the antipode. Uniform full-circle phase would
therefore give equal positive and negative fractions for any nonzero
response of this form. The crossing structure and coefficient
magnitudes expose the sensitivity in these simulations. The calculation
leaves the physical incoming ensemble and observable signal open. An
independent Codex Astra review checked the polynomial and root criteria.

## Replay

Use the Python, NumPy and SciPy versions from the
[cubic transport report](CUBIC_EXTERIOR_TRANSFER.md).
```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_phase_map.py > phase-replay.json
cmp cubic-phase-map.json phase-replay.json
OPENBLAS_NUM_THREADS=1 python -B cubic_phase_map.py --verify-lsoda > phase-lsoda-replay.json
cmp cubic-phase-map-lsoda.json phase-lsoda-replay.json
python -B plot_cubic_phase_map.py
```
