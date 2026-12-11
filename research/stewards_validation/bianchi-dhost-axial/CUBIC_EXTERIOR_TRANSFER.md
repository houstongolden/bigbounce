# Third-harmonic transport through a smooth axial bounce bridge

At the fixed comoving wavenumber of the parent bridge study, propagating the
quadratic and cubic state through the transition changes the outgoing axial
intrinsic-curvature harmonic. Restarting with the entire dynamical state
recovers the uninterrupted result. Keeping the two linear coordinates and
resetting the twelve quadratic and cubic coordinates at the right edge of
the bridge gives a different preparation for the same subsequent background.

This uses the explicit-clock unitary-gauge ADM interpolation of the parent
study. Solve the instantaneous homogeneous and second-harmonic constraints
and evolve the fundamental and third-harmonic tensor responses with the
local Hubble rate, shear, lapse velocity, pressure, braiding and tensor
coefficients. The third harmonic is read from the intrinsic spatial
curvature. With the shared normalization, its reported coefficient is
9 times the third-harmonic tensor amplitude plus twice the product of the
linear amplitude and the second-harmonic scalar curvature coordinate.

The finite input clock is −5.1, the output is 0.0931431588607898, and the fixed
comoving wavenumber is 8.906660565627987 × 10⁻⁶ in the parent units. Two real
standing-wave preparations start with zero higher-order dynamical coordinates.
One begins at unit displacement and zero momentum. The other begins at zero
displacement with momentum set by the local linear oscillator frequency and
volume in the same canonical convention. Source terms determine the lapse and
shift even at zero higher-order dynamical coordinates.

| Bridge half-width | Preparation | Linear tensor at exit | Outgoing curvature coefficient at 3k | After higher-order reset |
| ---: | --- | ---: | ---: | ---: |
| 0.01 | Displacement | −10.569953 | −876.430551 | 0.137628 |
| 0.01 | Velocity | 3.441033 | 8,817.329264 | 0.011401 |
| 0.02 | Displacement | −10.569637 | −877.036802 | 0.017503 |
| 0.02 | Velocity | 3.441951 | 8,818.234002 | 0.001563 |

DOP853 and Radau agree to approximately 1.2 × 10⁻⁶ relative on the four
uninterrupted third harmonics. At six clocks in each run, independent
Fourier quadrature, scalar constraint stationarity, homogeneous directional
derivatives and complex-step Fourier forcing agree with the evolution
kernels. Every full-state restart recovers the outgoing dynamical state to
the stated numerical tolerance. Reset carries the same outgoing linear
pair. The large numerical coefficients reflect the unit-normalized expansion.
The physical third-order correction scales with the cube of the initial
amplitude. These four evaluations address classical axial preparations in
this explicit bridge. The calculation leaves quantum initial conditions,
nonaxial modes, perturbative control at finite amplitude, and observables open.

## Replay

From this directory, run the following with Python 3.14.4, NumPy 2.5.5 and
SciPy 1.18.1 on arm64 macOS.

```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_exterior_transfer.py > replay.json
cmp cubic-exterior-transfer.json replay.json
OPENBLAS_NUM_THREADS=1 python -B tensor_state_transport.py > legacy-replay.json
cmp tensor-state-transport.json legacy-replay.json
```

Both comparisons passed byte for byte on the Pro. The parent records pin
the initial clock, output clock, comoving wavenumber and normalization.
