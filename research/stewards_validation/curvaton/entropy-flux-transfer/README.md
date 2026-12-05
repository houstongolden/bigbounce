# Finite-band curl of the spectator momentum flux

The largest of the nine sampled values is at the bounce, where the connected squared spatial curl is (1.3396653\times10^{-18}\,t_B^{-10}). Slices at equal scale factor have different flux statistics. At (t/t_B=+1) the power is 9.42136 times its value at −1. At +1000 the power has fallen to (2.25908\times10^{-28}\,t_B^{-10}), yet remains much larger than on the corresponding incoming slice.

| Absolute time / tB | Contracting C tB¹⁰ | Expanding C tB¹⁰ | Expanding / contracting |
|---:|---:|---:|---:|
| 1 | 5.96866e−20 | 5.62328e−19 | 9.42136 |
| 10 | 2.92187e−26 | 9.38552e−22 | 3.21217e4 |
| 100 | 1.41811e−33 | 5.19187e−25 | 3.66112e8 |
| 1000 | 6.91479e−41 | 2.25908e−28 | 3.26703e12 |

With (a_B=t_B=1), the background has (a=(1+t^2)^{1/3}). We evolved (g_k=3\sqrt{2}k^{3/2}u_k) from the same incoming dust positive-frequency state as the finite-k reference. The estimator integrates
(p^2q^2|\dot g_p g_q-g_p\dot g_q|^2\,d\ln p\,d\ln q)
over (0.0003\le q\le p\le0.03) and multiplies by (2/[3(36\pi^2)^2a^4]). The angular factor and triangular-domain normalization are included once. A common logarithmic growth rate on both legs would cancel from the determinant. The finite-k differences persist through the bounce, allowing equal-scale-factor slices to differ even on this symmetric background.

Gauss–Legendre orders 20 and 32 agree to a maximum fractional difference of 6.4e−12. Starting at −1e8 instead of −1e7 changes the result by at most 2.0e−11; relaxing the solver tolerance by 100 changes it by at most 9.7e−10. The original mode solver reproduces the late complex field and derivative to 1.6e−12 relative. Equal legs cancel to 2.8e−20 absolute in floating point. Independently integrating the KG identity (d[a^3(\dot g_p g_q-g_p\dot g_q)]/dt=(q^2-p^2)a g_p g_q) for three distinct pairs matches the directly differentiated determinant at all nine times to 1.2e−11 relative. The identity check shares the integrated field values and initial state.

Run `OPENBLAS_NUM_THREADS=1 python transfer.py` with NumPy and SciPy to regenerate [the numerical receipt](result.json). This finite-band result describes matter on the prescribed geometry. Spacetime curvature and the final scalar amplitude require additional dynamics.
