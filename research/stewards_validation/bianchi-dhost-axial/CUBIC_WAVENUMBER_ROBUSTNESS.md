# Preparation sensitivity of the phase-root transitions

The reference result used DOP853 to solve the background and transport, started with zero higher-order harmonics at clock `−5.50`, and matched the same normalized linear target at clock `−5.10`. Recomputing the background, linear match, and reduced nonlinear transport with LSODA gave the same root counts at all four endpoints of the reference brackets. The largest absolute change in the normalized discriminant was 0.002194 after rounding up. The smallest LSODA endpoint magnitude was 0.001872. This is agreement of two numerical solutions at the sampled points. A certified bound on integration error is still needed for a rigorous sign guarantee at the closest endpoint.

In the preparation control, the phase and scale of the matched linear wave stayed fixed. We initialized higher harmonics to zero at `−5.51` or `−5.49`, recomputed the transported higher state, and located the two sign-changing brackets in each case.

| Zero-harmonic preparation clock | Three to one root, ratio bracket | One to three roots, ratio bracket | Root count at ratio 0.8 |
| --- | --- | --- | --- |
| −5.51 | 0.79891406–0.79906641 | 0.79956641–0.79974023 | 3 |
| −5.50 | 0.79921875–0.79937500 | 0.80000000–0.80015625 | 1 |
| −5.49 | 0.79961719–0.79975195 | 0.80038672–0.80050195 | 1 |

![Sign-changing brackets for the three preparation clocks](cubic-wavenumber-robustness.png)

At ratio 0.8, the reset control starts both cases at `−5.51` and uses a common intermediate state at `−5.50`. Carrying that complete state forward reproduces the three-root case of the early preparation. Clearing only its nonlinear coordinates reproduces the one-root case of the reference preparation. The largest difference in cubic coefficients after scaling by the largest corresponding reference coefficient was below 3.2 × 10⁻¹¹ in this check. The distinction therefore survives both a fixed matched linear pair and the use of the same integration breakpoints.

These are sampled brackets for zeros of the specified classical cubic coefficient under a stated nonlinear preparation. The experiments leave the total number of crossings, the change in width, and sensitivity to other backgrounds unresolved. A physically motivated prescription for the incoming nonlinear state is needed before the wavelength location can be interpreted as a prediction.

Run from this directory using the Python, NumPy and SciPy environment of the preceding scan.

```sh
OPENBLAS_NUM_THREADS=1 python cubic_wavenumber_robustness.py
```

[Reference bracket study](CUBIC_WAVENUMBER_BRACKETS.md) · [Computed samples and reset control](cubic-wavenumber-robustness.json) · [Replay](cubic_wavenumber_robustness.py)
