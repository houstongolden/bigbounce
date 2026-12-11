# Phase-root transitions with fully carried history

The preceding wavelength scan sampled three, one, and three projective phase roots at wavenumber ratios 0.76, 0.80, and 0.82 with fully carried history. Separate adaptive scans halved each interval until the sign-changing endpoints were within 0.0002. Each sample integrated the six-state subsystem from the same early preparation, matched the linear state, and carried the four nonlinear coordinates to the exit. Four angular evaluations gave the binary cubic coefficients. The discriminant used these coefficients divided by their largest absolute entry.

| Transition with increasing wavenumber | Ratio bracket | Normalized discriminant at endpoints |
| --- | --- | --- |
| Three roots to one | 0.79921875–0.79937500 | +0.125070, −0.004065 |
| One root to three | 0.80000000–0.80015625 | −0.029744, +0.028919 |

![Sampled normalized discriminants and the two sign-changing brackets](cubic-wavenumber-brackets.png)

The full 14-state equations reproduced the sign changes at the interpolation-based stationary phases. The four direct exit coefficients were +42.890528, −1.433508, −29.277851, and +25.904420 in the order of the table. The largest absolute discrepancy with the reduced cubic was below 3.7 × 10⁻⁷. This check compares full and reduced state transport at the same model settings. The brackets establish at least one crossing in each interval under continuity. They leave the number of additional crossings unresolved. Local fold uniqueness needs a direct derivative test at a located double root. These results apply to the specified initial history and background.

Replay with the same Python, NumPy and SciPy environment as the wavelength scan.

```sh
OPENBLAS_NUM_THREADS=1 python cubic_wavenumber_brackets.py
```

[Previous scan](CUBIC_WAVELENGTH_MAP.md) · [Samples and full checks](cubic-wavenumber-brackets.json) · [Replay](cubic_wavenumber_brackets.py)
