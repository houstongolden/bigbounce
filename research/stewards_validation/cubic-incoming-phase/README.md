# Phase available before entry on the axial bounce branch

This check uses the same frozen Case 1 benchmark and contracting interval as the [earlier-preparation scan](../cubic-incoming-window/README.md), from field value −0.3559004 to −0.16. The canonical tensor variable is the tensor amplitude times the square root of the spatial volume. Its proper-time equation takes the oscillator form with frequency squared `Ω² = F(k/a∥)² − 3Ḣ/2 − 9H²/4`. Integrating `Ω dφ/(2πφ̇)` measures the accumulated phase in units of a full cycle. The audit changes only the formal wavenumber in this linear diagnostic.

| Wavenumber relative to the reference | Maximum sampled frequency variation | Integrated phase (cycles) |
| ---: | ---: | ---: |
| 1 | 3.0095 | 0.02598 |
| 43.5055 | 0.1 | 0.1064 |
| 128.0300 | 0.01 | 0.3047 |
| 421.6222 | 0.00204 | 1.0000 |

The threshold rows use the first sampled downward crossings of the chosen diagnostic levels. These are phase and frequency diagnostics over a fixed interval. The effective-theory range and the physically selected exterior state remain open.

At the formal coordinate-gain zero from the [boundary gain audit](../cubic-boundary-gain/README.md), the fundamental has wavenumber (108.70913 k_0). The gain zero belongs to its third harmonic at (326.12739 k_0). They are different oscillator evaluations.

| Harmonic at the gain-zero setting | Maximum sampled frequency variation | Integrated phase (cycles) |
| --- | ---: | ---: |
| Fundamental | 0.01339 | 0.2591 |
| Third harmonic | 0.00273 | 0.7737 |

![Two log-scale plots show the maximum frequency variation falling through 0.01 at 128 times the reference mode, while integrated phase reaches one cycle at 422 times the reference mode.](phase-and-frequency.png)

DOP853 and Radau agree to the displayed precision with 401 and 801 field samples and finite-difference steps of 10⁻⁵ and 5×10⁻⁶. Codex Astra confirmed the canonical frequency and phase normalization. An independent Grok Bot replay reproduced the five original phase evaluations and flagged the harmonic attribution, which this table makes explicit. The sampled minimum frequency variation is sensitive to resolution near a zero of the derivative, so the tables use maxima only.

## Reproduce

Run from the repository root with NumPy, SciPy and Matplotlib installed.

```sh
python -B research/stewards_validation/cubic-incoming-phase/audit.py \
  > research/stewards_validation/cubic-incoming-phase/receipt.json
python -B research/stewards_validation/cubic-incoming-phase/plot.py
```
