# Before, during and after the smooth bridge

The third-harmonic signal in the four [cubic transport trials](CUBIC_EXTERIOR_TRANSFER.md)
is dominated by forcing generated before the interpolation window. That forcing contributes
99.43–99.999% of the sum of absolute window contributions. The bridge and the subsequent
interior still transport the state. In both displacement trials their newly generated
contributions partly cancel the earlier response.

![Signed partial contributions to the exit curvature. Before-bridge forcing dominates the four simulations.](cubic-window-attribution.png)

| Half-width | Input | Before bridge | In bridge | After bridge | Full exit |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0.01 | Displacement | −879.148705 | +2.582962 | +0.137628 | −876.428091 |
| 0.01 | Velocity | +8817.212611 | +0.104769 | +0.011401 | +8817.328779 |
| 0.02 | Displacement | −882.119685 | +5.067817 | +0.017503 | −877.034341 |
| 0.02 | Velocity | +8818.032863 | +0.199103 | +0.001563 | +8818.233524 |

## Attribution and checks

With the linear wave fixed, collect the second-harmonic scalar and third-harmonic
tensor canonical pairs into (x=(Z,P_Z,a_3,p_3)). Their evolution is an affine
system (x'=M(phi)x+s(phi)). Form the homogeneous matrix by setting the
linear pair's quadratic forcing to zero in the constraints. Evaluate the
affine source at zero higher-order state using the actual pair forcing.
This includes the direct effect on the third harmonic of the induced lapse
and shift, alongside the second-harmonic state subsequently converted into
tensor response. The spatial curvature at exit projects onto
(r=(2A_{
m exit},0,9,0)).

Evolve three systems that each receive the source in one window and
retain the same homogeneous operator all the way to exit. Separately
evolve the adjoint (lambda'=-M^mathsf{T}lambda) backward from
(lambda_{
m exit}=r^mathsf{T}) and integrate the weighted source in
each window. The two implementations agree within (3.8	imes10^{-8})
relative on the twelve signed entries. The summed forward contributions
agree with the direct full-state projection within (2.4	imes10^{-5})
absolute. The after-window contribution matches the outgoing curvature
after the parent's bridge-edge reset. The higher-accuracy full solve here
differs from the archived parent by up to (2.9	imes10^{-6}) relative.
For the numerical method, see [SUNDIALS adjoint integration](https://sundials.readthedocs.io/en/v7.3.0/cvodes/Usage/ADJ.html).

These numbers are conditional on the same four finite-clock classical
preparations, one wavenumber, that specific interpolation, and the
chosen window boundaries. Absolute contribution shares measure the
relative size of signed terms. They carry no probability interpretation.
Changing the initial state, wave phase, or the boundaries can change the
attribution. The calculation leaves quantum initial data and observable
predictions open.

## How the earlier contribution accumulates

The earliest window covers most of the interval in the scalar clock.
To test whether its result is spread uniformly, divide it into four
equal clock bins and repeat the signed forward and adjoint calculations.

| Half-width | Input | First quarter | Second quarter | Third quarter | Fourth quarter |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0.01 | Displacement | −976.847 | +1125.652 | −609.365 | −418.589 |
| 0.01 | Velocity | +5928.389 | +2647.868 | −197.723 | +438.679 |
| 0.02 | Displacement | −772.940 | +848.011 | −515.860 | −441.330 |
| 0.02 | Velocity | +5367.619 | +3302.665 | −306.973 | +454.721 |

The first two bins supply about 63–67% of the sum of absolute early-bin
contributions for displacement, and about 92–93% for velocity. In both
displacement trials the first two bins partially cancel, so the signed
response depends on the later two. For the velocity trials the first
two bins add and dominate. The bin boundaries are defined in the field
clock and do not have equal proper-time duration. The subdivided terms
sum to the original before-bridge contribution within the numerical
closure tolerance.

Claude Code Sonnet 5.5 via first-party OAuth independently confirmed
the adjoint sign and window construction and suggested the subdivision.
Recomputing the reviewer’s tolerance concern from the archived values,
the velocity case at half-width 0.01 has an absolute difference of
\(3.0238\times10^{-6}\) and a relative difference of
\(3.43\times10^{-10}\) for the before-bridge term.

## Replay

From this directory, with the Python and SciPy versions in the parent
report, run:

```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_window_attribution.py > window-replay.json
cmp cubic-window-attribution.json window-replay.json
OPENBLAS_NUM_THREADS=1 python -B cubic_prebridge_subwindows.py > subwindow-replay.json
cmp cubic-prebridge-subwindows.json subwindow-replay.json
python -B plot_cubic_window_attribution.py
```

The plot used Matplotlib 3.11.2. The source split was independently checked
by Codex Astra on the Pro.
