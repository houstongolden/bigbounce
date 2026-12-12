# Independent arithmetic for the reference clock ordering

This checks the three matched prescriptions in the [writer table](MANUSCRIPT.md) at the two fixed roots of g = 1. The [C++ program](mpfr_check.cpp) uses MPFR endpoints with outward rounding and no Python, Arb, FLINT or previously saved trajectory. The same Pro Codex steward wrote both implementations. This tests dependence on the numerical backend. External replication and the physical interpretation still require separate review.

## Replay

Use C++17, MPFR, GMP and assertions. On the Pro the compiler is Apple Clang 17 and MPFR is 4.2.2. From this directory, with Homebrew on Apple Silicon, run

    c++ -std=c++17 -O3 mpfr_check.cpp $(pkg-config --cflags --libs mpfr) -I$(brew --prefix gmp)/include -L$(brew --prefix gmp)/lib -o ./mpfr-check
    ./mpfr-check

A failed assertion, nonzero exit or incomplete transcript invalidates the run. Intervals print with separate downward and upward rounding.

## Different normalization and shooting condition

Use the same reduced equations as the [proper-time calculation](PROPER-BAND.md). Replace its shifted normalized momentum v by p = wv. Since w is proportional to shear, ẇ = −3Hw. With x = r², q the squared physical wave number at r = 1, Δ = 3s and L = Δ² + Gqx, integrate

    α = (Dp − Lζ)/C
    ζ̇ = Δζ + Dα
    ṗ = (Fqx − 3Δ²)ζ + Lα − (Δ + 3H)p
    Ṫ = −α
    q̇ = −2(H + 2s)q.

The program uses field time, dividing these rates by y. At entry q = H², ζ = 1 and T = 0. Write f = 3Ḣ − qx. The field expansion is R = −p − 3bα/2. Add fT for elapsed time or fyα/ẏ for kinetic time. The program evaluates y/ẏ only at the two endpoints. No crossing of ẏ inside the interval invalidates these local graphs.

For each prescription, compute c = −∂R/∂p at entry and check c > 0 over x in [0,1]. Solve R = 0 by setting p = R(p=0)/c. For the derivative column, evaluate the differentiated residual at this initial p with pₓ still zero, then divide by c to obtain pₓ. This launches the remaining direction at fixed entry expansion. The elapsed clock starts on the field slice. The kinetic prescription changes both endpoints.

One trajectory evaluates the response at the **rounded** table anchor x₀. A second evolves the state and its x derivative on the full interval. For each strictly negative derivative enclosure S the candidate interval is x₀ − R(x₀)/S. Strict inclusion in (0,1) implies opposite endpoint signs by the mean value theorem and monotonicity implies uniqueness. Square roots yield the reported r intervals. Anchors improve precision and carry no assumption of a root. The x = 0 calculation only extends these equations algebraically.

## Integration safeguards

The entry and exit brackets are checked against the profile equation. At entry the Friedmann identity gives ρ = 3(H² − s²). The calibration 3s²/ρ = 0.01 therefore requires 101s² − H² = 0. Opposite residual signs on the seed edges establish existence by continuity. Shooting encloses the entire seed interval and requires no uniqueness assumption on that calibration. At the bounce the background components can be reset to the original seed enclosure by uniqueness of the regular background flow. Perturbations and q are carried through.

Every accepted step first verifies strict enclosure of the integral map on the proposed state box and the whole time interval. The field speed and C must remain positive. A straight-line graph propagates normalized Taylor coefficients by convolution, quotient recursion and the exponential derivative. Degrees 0–15 are evaluated at the step start. The degree-16 coefficient over the verified time and state box times the sixteenth power of the step bounds the remainder. Step adaptation uses ordinary machine numbers only to choose whether to retry, with interval remainders retained on every accepted step. The full-band derivative is integrated as an additional state. This calculation does not cover displaced events or the two crossed clock pairings.

## What supports the calibration and restart

For the profile equation use the denominator exp(−√200 φ) + exp(√50 φ). Its second derivative is strictly positive. Two disjoint sign changes against 2.2 isolate its only two intersections. The endpoint collision condition uses the **denominator's** convexity. The profile g itself need not be convex.

For E = 3H² − ρ − 3s², direct differentiation using the background equations gives Ė = −3HE. The bounce quadratic sets E = 0, so E remains zero on the regular segment. [Symbolic check](mpfr_identity.py) verifies this identity and 3s² − ρ/100 = 3(101s² − H²)/100 + E/100. The sign-changing edge tests use the same background equations as the whole-seed propagation. Strict integral-map inclusion and the lower bounds on y and C across that propagation give a regular flow for every seed between the edges. At a calibration root s is positive and ρ = 300s².

The bounce overlap assertion is a diagnostic. The reason to reuse the seed enclosure is stronger. For each seed the backward trajectory to entry and its forward return solve the same smooth first-order background system, independent of all transported perturbations. Positive y and C on the verified boxes exclude singular denominators. Local uniqueness on overlapping time segments forces the exact returned background to be its initial one. Restoring the seed box preserves the full family even though dependency information between components has been lost.

A supplied-source review by Claude Code Sonnet 5.5 on Pro checked the arithmetic, derivative columns and shooting argument without executing code. Its concerns motivated the explicit propagation identity and the restart explanation. In particular no monotonic kinetic clock through the bounce is assumed. The graph construction requires ẏ ≠ 0 locally at each endpoint, checked by the MPFR division guard. Interior transport uses the field clock only.

## Comparison

The [directed endpoint replay](mpfr-output.txt) uses clock indices 0 for elapsed, 1 for kinetic and 2 for field. Run `python mpfr_identity.py` with SymPy and `python compare_mpfr.py` with the standard library. The latter checks intersection with each original enclosure and the rounding of both new edges against the writer table. It also runs the existing ten-row-value check.

| Clock | Mixed r | Cubic r |
|---|---:|---:|
| Elapsed | 0.409808 | 0.350791 |
| Kinetic | 0.433156 | 0.366931 |
| Field | 0.455998 | 0.382334 |

The extra arithmetic check supports the ordering for the calibrated reference events only. Shared assumptions include the reduced equations, the profile sign, the time prescriptions and the mode convention. A common modeling error could survive both backends.
