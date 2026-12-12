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

## Second numerical review

A Pro Claude Code Sonnet 5.5 text review challenged normalization, convergence, root selection and subtraction errors. The following checks respond to those questions. The review model did not execute the solver.

**Entry row.** In the [MPFR program](../axial-expansion-bracket/mpfr_check.cpp), the entry lapse is (D p − L ζ)/C. With initial elapsed displacement zero, the measured row has momentum coefficient −(1 + factor D/C). The program encloses the opposite coefficient over the whole squared-wavenumber band and at each anchor and asserts strict positivity before dividing. Thus the entry row is nonzero and setting ζ = 1 selects a unique momentum in its kernel. The kinetic prescription changes the factor, so the check is repeated for each prescription. The cross-check now bisects 46 times. The displayed digits in the raw log diagnose numerical variation. Only six decimals are quoted in the proposal.

**Phase convention.** The stored momentum is dimensionless. The velocity is that momentum times the fixed momentum unit divided by volume. Dividing the momentum by the code variable `scale` therefore gives velocity divided by instantaneous frequency. To check this conversion separately, the scan requests velocity, volume, F and physical wavenumber K from the archived equations and recomputes the initial energy proportional to volume times (v² + F K² A²). Constancy is tested across initial preparations only.

**Root enumeration.** A second fit rotates the four fitting phases by π/8. A Cauchy root bound and derivative turning points partition each polynomial into monotone intervals. Ambiguous contacts fail the check. The scan brackets all real zeros of the fitted carried response at the reference restart and of the stationary polynomial at each restart. Nonzero leading coefficients exclude a missing vertical zero. Phases repeat up to sign after π. Full integrations at 32 additional phases per slice and the stationary angles test the shifted fit. This reuses the same underlying equations and integrators.

The reference fit gives **three** carried zeros modulo π. At −1.043554, −0.881679 and +0.608995 radians the changes are +5.2474e−10, +5.7691e−10 and +1.2323e−10 respectively. The proposal illustrates the largest of these three changes. The relative spread of initial energy was 9.77e−16. The largest sampled discrepancies from the second fit were 6.50e−14 in the carried coefficient and 4.93e−18 in the directly propagated change.

Full subtraction and direct difference evolution differed by at most 2.27e−14 in absolute value in the second scan. The maximum relative discrepancies by restart were 5.22e−6, 4.27e−5, 2.14e−4 and 3.86e−3, in table order. Small denominators degrade relative agreement. Use the difference evolution for the small response. These are measured discrepancies between numerical procedures, not certified error bounds. An independent high-precision integration in proper time remains open.

## Proper-time reproduction

[Solver](proper_phase.py) · [Run log](proper-phase.txt)

Run with Python 3.12 and python-flint 0.9.0 in this directory.

    python proper_phase.py 28 45
    python proper_phase.py 36 65

This implementation uses the three printed angles and expected changes from the field-time scan. The expected changes enter only the final assertions. It imports no background interpolant, trajectory or ODE code from that calculation. The underlying model, seed and parameters are shared.

The solver evolves the positive-velocity background backward from the bounce in proper time to the initial field event. It then jointly advances the background and nine waves, with initial angles at the fitted values and at offsets of ±1e−8 radians. The six variables per wave are amplitude, velocity, scalar second harmonic, its momentum per volume, tensor third harmonic and its momentum per volume. The remaining modes of the full system do not feed this sector at the retained order. At the reference event, three additional preparations clear both scalar data and match the incoming curvature and its proper-time derivative. Because the background field velocity is common and nonzero, this also matches the field derivative. The final differences come from subtracting two separately propagated harmonic coefficients.

At order n each next coefficient is the degree n−1 coefficient of the proper-time vector field divided by n. The two highest terms set the trial step. Newton iteration locates the field events on the local series. Midpoints are retained and the series remainder is not enclosed. Treat agreement across orders and step counts as a numerical cross-check. This is a second implementation by the same research team, not an external replication.

Both runs returned opposite signs on each pair of nearby phases. At the fitted angles the largest absolute carried coefficient was 5.362e−15, rounded up. The three matched changes agreed between runs to the 12 significant digits printed. The second run used 75, 45 and 48 time steps instead of 116, 75 and 74. These tests reproduce the change for a single background and reference restart.
