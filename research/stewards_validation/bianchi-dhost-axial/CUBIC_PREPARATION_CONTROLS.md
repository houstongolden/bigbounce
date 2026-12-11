# What changes when the incoming wave is restarted?

Replacing the state at a later field-clock value can reverse the sign of
the outgoing third harmonic. Carrying both the linear wave and the
higher-order state recovers the uninterrupted result. Replacing the
linear wave and clearing the higher orders are two distinct operations
whose signed effects do not generally add.

![The four restart controls and their signed outgoing third-harmonic coefficients.](cubic-preparation-controls.png)

| Input at −5.5 | Restart clock | Carry full state | Clear higher orders | Replace linear wave | Replace both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Displacement | −5.1 | −124.016 | +6131.183 | +852392.247 | −877.034 |
| Displacement | −4.7 | −124.016 | +4095.210 | +22776.591 | +392.567 |
| Velocity | −5.1 | −19107.062 | −8807.423 | +64945.058 | +8818.234 |
| Velocity | −4.7 | −19107.062 | −12643.131 | +61338.823 | −3420.681 |

Clearing higher orders alone reverses both displacement results and
neither velocity result. Replacing the linear pair while keeping the
old higher-order state yields positive coefficients in all four trials.
When that same linear replacement also clears the inherited state, two
of the coefficients are negative. The signed factorial interactions, in table order, are approximately
−859524, −26603, −66426, and −71223. The mismatched hybrids
are algebraic controls and their large coefficients require
correspondingly small amplitudes for perturbative use.

## Phase and normalization

Hold the background, wavenumber, input clock −5.5 and exit slice fixed
as in [the sensitivity study](CUBIC_SENSITIVITY.md). Transport both
initial local quadratures. At each restart rescale the canonical
momentum coordinate by $V_i\omega_i/P_{\rm unit}$.
Measure the radius and phase in the resulting two real coordinates.
The two later clocks are in the canonical exterior before the
interpolation. Re-solve lapse and shift constraints for each control.

After clearing higher orders, changing only the wave radius scales
the outgoing coefficient cubically and preserves its sign. Changing
only the phase to the fresh local quadrature flips the sign for the
displacement and velocity inputs at −5.1. At −4.7 it preserves each
sign. This comparison refers to the selected finite-clock classical
preparations. It leaves arbitrary phase superpositions, a physical
initial ensemble, and observable predictions open.

## Checks and replay

The DOP853 and LSODA runs use the same reconstructed background and
fixed canonical units. Full-state restarts recover the direct solution.
With a zero higher-order input, the fixed-phase rescalings reproduce
the cubic amplitude identities. Fresh preparations recover the results
archived in the earlier clock scan. The transported linear pair
preserves the determinant in the fixed canonical coordinates $(A,P)$
when divided by the determinant of the incoming pair. That input
determinant is $V_i\omega_i/P_{
m unit}$ at −5.5. Dividing the
momentum by its new local oscillator scale to quote a phase is a
separate calculation. Independent Codex Astra and Claude Code
Sonnet 5.5 reviews checked the normalization and the restart controls.
The two archived solvers agree on all 24 outgoing signs. Their largest
relative difference in the outgoing coefficients is 1.84 × 10⁻⁶.
An earlier attempt at a looser LSODA tolerance missed the numerical
threshold, so the archived LSODA run uses the tighter tolerance. The
replay writes each solver to its own record.

Run with the Python, NumPy and SciPy versions pinned in the
[cubic transport report](CUBIC_EXTERIOR_TRANSFER.md).

```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_preparation_controls.py > controls-replay.json
cmp cubic-preparation-controls.json controls-replay.json
OPENBLAS_NUM_THREADS=1 python -B cubic_preparation_controls.py --method LSODA > controls-lsoda-replay.json
cmp cubic-preparation-controls-lsoda.json controls-lsoda-replay.json
python -B plot_cubic_preparation_controls.py
```
