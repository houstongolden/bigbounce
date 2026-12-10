# Endpoint comparisons miss changes in the phase-root count

In a scan of 13 axial modes, four wavenumbers retain three phase zeros
at both ends of the inherited-state interpolation but have only one
zero over part of the interval. Comparing only cleared and fully
carried initial data would miss both transitions. At 0.80 times the
reference wavenumber the phase-root count changes from three to one
and stays at one through the fully carried endpoint.

![Sampled one-to-three and three-to-one zero-count transitions across 13 wavenumbers.](cubic-wavelength-map.png)

| Wavenumber / reference | Inherited fraction where three become one | Inherited fraction where one becomes three |
| ---: | ---: | ---: |
| 0.76 | 0.03006 | 0.53111 |
| 0.80 | 0.21001 | — |
| 0.90 | 0.21903 | 0.84979 |
| 0.95 | 0.06329 | 0.73723 |
| 1.05 | 0.05501 | 0.81819 |

The other eight sampled modes had three zeros throughout the tested
inheritance interval. The table identifies events at the sampled
modes. The scan leaves the locations and connectivity of boundaries
between these modes unresolved.

## Reduced evolution and checks

The axial third harmonic depends on the linear axial tensor,
the driven second-harmonic scalar canonical pair, and the
third-harmonic tensor canonical pair. Their six coordinates form
a closed subsystem in this truncation. The evolution reconstructs
the constrained lapse and shift at each step. The exit coefficient
uses $9a_3+2AZ$ as in the [matched-wave calculation](CUBIC_PHASE_HISTORY.md).

At six clocks per wavenumber, all six derivatives agreed with the
full 14-state equations using a nonzero probe in all 14 entries.
The three archived wavenumbers reproduced both full phase cubics
within the numerical threshold. Each sampled phase map was fitted
in the same local quadratures with the linear pair held fixed.
Discriminant zeros were retested in rotated projective charts.
Crossing the vertical phase axis leaves the root count unchanged
unless there is also a discriminant zero. Three modes had a
vertical-axis crossing within the inherited-state interval. In particular,
the vertical-axis passage at $k/k_0=0.76$ occurs close to the
one-to-three transition and is resolved separately.

Full 14-state integrations confirmed opposite signs at the predicted
critical phase on both sides of the three-to-one transition at 0.90
and the one-to-three transition at 0.76. The four direct values
agreed with the six-state cubic prediction within $7\times10^{-7}$
absolute. Independent Codex Astra review checked the closure of
the six-state equations and the distinction between chart transitions
and discriminant zeros.

The result is conditional on the reconstructed bridge, axial
propagation, and finite-clock classical input used in the preceding
study. It leaves physical initial data and observational tests open.

## Replay

Use the environment from
[the cubic transport report](CUBIC_EXTERIOR_TRANSFER.md).
```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_wavelength_map.py > wavelength-replay.json
cmp cubic-wavelength-map.json wavelength-replay.json
OPENBLAS_NUM_THREADS=1 python -B cubic_wavelength_map.py --check-full > wavelength-full-replay.json
cmp cubic-wavelength-map-full.json wavelength-full-replay.json
python -B plot_cubic_wavelength_map.py
```
