# Earlier nonlinear forcing changes the phase crossings

At 0.8 times the reference wavenumber, the outgoing third harmonic has
three zero crossings per half turn when the higher-order state is
cleared at the matching clock. When earlier higher-order state is
carried to that same clock, the count falls to one. The two simulations
share the linear wave at the matching clock and propagate through the
same subsequent background. At the other two sampled wavenumbers both
preparations still have three crossings.

![Phase maps for the same linear wave with fresh or inherited higher-order state. The longer mode has one crossing with inheritance and three after clearing.](cubic-phase-history.png)

| Wavenumber relative to reference | Fresh crossing angles | Carried crossing angles | RMS of coefficient difference |
| ---: | --- | --- | ---: |
| 0.8 | 48.263°, 138.253°, 172.742° | 18.078° | 3479.1 |
| 1.0 | 47.507°, 137.656°, 174.291° | 29.404°, 75.498°, 166.861° | 4835.9 |
| 1.2 | 47.016°, 137.323°, 174.437° | 45.491°, 135.601°, 174.890° | 1577.3 |

The RMS is over uniform local phase in the wavelength-normalized
coefficient. It measures disagreement between the two preparations.
It is a comparison within this sampled grid. A dimensional comparison
across modes needs the outgoing physical wavenumber squared.

## Matching the linear trajectory

Let $T_k$ be the fundamental matrix of the two fixed canonical linear
coordinates from the input clock −5.5 to the matching clock −5.1.
Solve $T_k z_i=z_*$ for each unit local phase pair $z_*$ at −5.1. The
earlier launch starts with that inverse-mapped linear pair and zero
higher-order coordinates. At −5.1 the computed linear pair agrees with
the target within numerical tolerance. The carried run uses the exact
common target pair and the inherited higher-order coordinates. The
fresh run uses the same target pair and clears the higher-order
coordinates. Both recompute constrained lapse and shift. The bridge
half-width is 0.02 and the exit slice is fixed.

Each map has the same homogeneous cubic form as the
[local phase study](CUBIC_PHASE_MAP.md). Direct integrations checked
three other phases per preparation and the sign on either side of
each predicted zero. LSODA independently recovered the one-versus-three
crossing count at 0.8 times the reference wavenumber. The recovered
angles agreed within 2.7 × 10⁻⁹ radians. The launch-to-match linear transfer preserves
canonical area. Its condition number in local oscillator coordinates
is less than 1.009 for these modes.

## Isolating the inherited response

For one nonfit phase at each wavenumber, propagate only the difference
state in the four-coordinate scalar and third-harmonic sector. The
common quadratic-wave source cancels, so the difference evolves with
the homogeneous operator along the same linear trajectory. The
predicted curvature difference agrees with subtracting the two full
simulations to within 1.09 × 10⁻⁶ absolute across those three checks.
Codex Astra independently checked the inverse matching, canonical area,
and difference-state test.

The simulations describe finite-clock classical preparations in a
fixed reconstructed bridge. They constrain the interpretation of the
three-crossing pattern and leave the physical incoming state and
observable consequences open.

## Replay

Use the Python, NumPy and SciPy versions from the
[cubic transport report](CUBIC_EXTERIOR_TRANSFER.md).
```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_phase_history.py > history-replay.json
cmp cubic-phase-history.json history-replay.json
OPENBLAS_NUM_THREADS=1 python -B cubic_phase_history.py --check-memory > history-memory-replay.json
cmp cubic-phase-history-memory.json history-memory-replay.json
OPENBLAS_NUM_THREADS=1 python -B cubic_phase_history.py --check-longer-mode > history-lsoda-replay.json
cmp cubic-phase-history-lsoda.json history-lsoda-replay.json
python -B plot_cubic_phase_history.py
```
