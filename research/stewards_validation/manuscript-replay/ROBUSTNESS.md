# What survives a change of input?

Companion to the [two review copies](PROPOSALS.md). These tests use the same equations and calibration. Independent external replication remains open.

## Cubic curvature

**Report the absolute difference first.** The 0.241 ppm comparison describes one wave at one restart. At fixed incoming energy the carried exit coefficient crosses zero while the matched reset still changes the result. A percentage near that crossing can be arbitrarily misleading.

Restart field | Change for original wave | ppm of original carried value | Largest absolute change over phase
--- | ---: | ---: | ---:
−0.08 | 1.26711e−8 | 6.48839 | 1.89809e−8
−0.04 | 1.68846e−9 | 0.86459 | 2.34578e−9
−0.020392528 | 4.70706e−10 | 0.24103 | 6.23265e−10
0 | 2.73797e−11 | 0.01402 | 3.40988e−11

Changes are reset minus carried in the cubic coefficient of exit curvature. The original carried value is 0.001952892251. At each restart we clear the second-order scalar pair and compensate the third-order tensor pair to preserve curvature and its field derivative. Earlier restarts change both the removed state and the remaining evolution.

At the reference restart, rotating the initial wave by −0.8816789768531 radians gave a carried coefficient below 1e−13 in magnitude and a change of +5.76912e−10. At ±1e−5 radians around this angle the carried values were −8.22219e−9 and +8.22318e−9. The change stayed positive near +5.76912e−10 on both sides. This is numerical evidence of cancellation. It establishes neither a large physical signal nor a probability for these initial conditions.

[Calculation](wave_scan.py) · [Output](wave-scan.txt)

Rotate amplitude and velocity divided by instantaneous frequency at the early slice, holding their squared norm fixed. Higher initial orders vanish. The linear solution scales linearly with the pair, the scalar forcing quadratically and the tensor response cubically. The compensation preserves this degree. Four DOP853 shots therefore determine each homogeneous cubic in cosine and sine. Check two unused angles with Radau and compare direct difference evolution with subtraction of full trajectories. For the absolute maximum check the real roots of (1+u²)P′−3uP for u = tan θ and P the cubic numerator, plus the missing vertical direction. Reintegrate the maximizing wave. These are numerical extrema on four slices only.

## Axial expansion

The [fixed-step C++ calculation](fixed_clocks.cpp) evolves both initial columns with RK4 and bisects the response determinant. At 4096 steps per side all six estimates fell inside the [MPFR brackets](../axial-expansion-bracket/mpfr-output.txt). [Grid refinements](fixed-clocks.txt) list field to proper time, kinetic to kinetic and field to field in order. This checks implementation and convergence. It supplies no additional uniqueness proof.

## Replay

From this directory with an existing writable scratch directory and Git object 190a13522684c3ae56db82bf087698e926ee631a available, run the following. Tested on Pro with Python 3.12, NumPy 2.5.5 and SciPy 1.18.1. Compare rounded values across platforms since long double precision varies.

```sh
c++ -O3 -std=c++17 fixed_clocks.cpp -o "${SCRATCH:?}/fixed_clocks"
"$SCRATCH/fixed_clocks"
python wave_scan.py "$SCRATCH"
```
