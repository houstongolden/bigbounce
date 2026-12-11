# Smooth onset of the incoming higher-order forcing

At fixed matched linear phase, the reduced four-coordinate system for the higher harmonics is affine. Replace its source (s(phi)) by (w(phi)s(phi)) and keep its homogeneous operator fixed. The canonical momentum shift depends on the background. Scaling the three constraint source terms is therefore equivalent to scaling the affine source in the shifted coordinates. Both calculations start with zero dynamical higher-order data. The original equations apply after the ramp finishes.

For the quintic (w(r)=10r^3-15r^4+6r^5), with (r) going from zero to one over the selected clock width, (w'(r)=30r^2(1-r)^2). By linearity and exchanging the order of the two finite integrals, the ramped output is a weighted average of abrupt-start outputs for starts inside the ramp interval, with this normalized density. This identity applies to the raw cubic phase map. Its root count and discriminant must be computed from the resulting map.

This is a sensitivity control for how the forcing begins. The two clock widths used here represent different numbers of wave oscillations at the two starts. An incoming state selected by physical boundary conditions requires more evidence.

## Fixed clock widths

The wavenumber is 0.8 times the reference. The normalized linear state at the match is fixed for each sampled phase. Both abrupt-onset controls recover the earlier direct cubic coefficients within 3.4 × 10⁻⁸ of the largest corresponding reference coefficient.

| Onset | Roots at −7.50 | Roots at −8.00 | Largest difference relative to the −8.00 peak | Difference after each curve is peak-normalized |
| --- | ---: | ---: | ---: | ---: |
| Abrupt | 3 | 3 | 79.06% | 76.83% |
| Ramp 0.05 | 1 | 1 | 25.24% | 1.65% |
| Ramp 0.16 | 1 | 1 | 25.24% | 1.71% |

![Cubic phase maps for two starts and three forcing onsets, on one vertical scale](cubic-exterior-switch.png)

The maxima come from the stationary phases of the fitted cubic on a half turn. The ramp removes most of the difference in phase-map shape across this pair of starting surfaces. The absolute peak at −8.00 is still about 34% higher than the peak at −7.50 for either ramp. Thus the finite preparation affects both the root topology and the amplitude. A local high-frequency diagnostic cannot fix either by itself.

## Equal oscillation counts

The fixed clock ramps cover 12.90 and 38.77 oscillations at −7.50 and 23.04 and 69.27 at −8.00. The matched-count control shortens the ramps at −8.00 to 0.027626 and 0.085867 clock units. Both maps still have one root for each positive width. Their maximum differences are 25.72% and 26.82% of the earlier map's peak. After peak normalization the differences are 1.68% and 1.81%. The distinction between shape and amplitude survives both ways of setting the ramp duration.

## Amplitude across four starting clocks

For the 0.16-clock-unit ramp, the peak divided by the square root of the local wavenumber-to-curvature ratio varies by 0.29% across four starts. This relation was identified from the finite scan. It leaves the cause and any past asymptotic scaling open.

| Start | Wavenumber / curvature | Absolute peak | Peak / square root of ratio | Roots |
| ---: | ---: | ---: | ---: | ---: |
| −6.50 | 438.7 | 7,166.9 | 342.18 | 1 |
| −7.00 | 783.8 | 9,591.6 | 342.60 | 1 |
| −7.50 | 1,400.4 | 12,832.6 | 342.92 | 1 |
| −8.00 | 2,502.1 | 17,164.6 | 343.15 | 1 |

At the −8.00 start and phase π/4, RK45 reproduced the three DOP853 values for abrupt onset and the two positive widths to within 0.01%. This check covers one phase. The reported root counts come from the four-phase cubic fits.

## Replay

Use the Python, NumPy and SciPy environment of the preceding cutoff study.

```sh
OPENBLAS_NUM_THREADS=1 python -B cubic_exterior_switch.py
OPENBLAS_NUM_THREADS=1 python -B cubic_exterior_switch.py --match-cycles
OPENBLAS_NUM_THREADS=1 python -B cubic_exterior_switch.py --amplitude-ladder
OPENBLAS_NUM_THREADS=1 python -B cubic_exterior_switch.py --rk45-probe
python -B plot_cubic_exterior_switch.py cubic-exterior-switch.json cubic-exterior-switch.png
```

[Incoming cutoff study](CUBIC_INCOMING_CUTOFF.md) · [Numerical archive](cubic-exterior-switch.json) · [Replay code](cubic_exterior_switch.py)
