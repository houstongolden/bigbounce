# Phase available before entry on the axial bounce branch

This check uses the same frozen Case 1 benchmark and contracting interval as the [earlier-preparation scan](../cubic-incoming-window/README.md), from field value −0.3559004 to −0.16. The canonical tensor variable is the tensor amplitude times the square root of the spatial volume. Its proper-time equation takes the oscillator form with frequency squared `Ω² = F(k/a∥)² − 3Ḣ/2 − 9H²/4`. Integrating `Ω dφ/(2πφ̇)` measures the accumulated phase in units of a full cycle. The audit changes only the formal wavenumber in this linear diagnostic.

| Wavenumber relative to the reference | Maximum sampled frequency variation | Integrated phase (cycles) |
| ---: | ---: | ---: |
| 1 | 3.0095 | 0.02598 |
| 43.5055 | 0.1 | 0.1064 |
| 108.7091 | 0.01339 | 0.2591 |
| 128.0300 | 0.01 | 0.3047 |
| 421.6222 | 0.00204 | 1.0000 |

The threshold rows use the first sampled downward crossings of the chosen diagnostic levels. The 108.7091 row is the formal coordinate-gain zero from the [boundary gain audit](../cubic-boundary-gain/README.md). The table reports phase accumulation over the finite interval. The effective-theory range at the short wavelengths and the physically selected exterior state remain open.

![Two log-scale plots show the maximum frequency variation falling through 0.01 at 128 times the reference mode, while integrated phase reaches one cycle at 422 times the reference mode.](phase-and-frequency.png)

DOP853 and Radau agree to the displayed precision with 401 and 801 field samples and finite-difference steps of 10⁻⁵ and 5×10⁻⁶. A separate Codex Astra review confirmed the canonical frequency, phase normalization and interpretation of the crossings.

## Reproduce

Run from the repository root with NumPy, SciPy and Matplotlib installed.

```sh
python -B research/stewards_validation/cubic-incoming-phase/audit.py \
  > research/stewards_validation/cubic-incoming-phase/receipt.json
python -B research/stewards_validation/cubic-incoming-phase/plot.py
```
