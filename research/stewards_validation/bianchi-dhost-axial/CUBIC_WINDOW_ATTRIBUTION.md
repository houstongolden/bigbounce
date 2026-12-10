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
(r=(2A_{m exit},0,9,0)).

Evolve three systems that each receive the source in one window and
retain the same homogeneous operator all the way to exit. Separately
evolve the adjoint (lambda'=-M^mathsf{T}lambda) backward from
(lambda_{m exit}=r^mathsf{T}) and integrate the weighted source in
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

## Replay

From this directory, with the Python and SciPy versions in the parent
report, run:

```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_window_attribution.py > window-replay.json
cmp cubic-window-attribution.json window-replay.json
python -B plot_cubic_window_attribution.py
```

The plot used Matplotlib 3.11.2. The source split was independently checked
by Codex Astra on the Pro.
