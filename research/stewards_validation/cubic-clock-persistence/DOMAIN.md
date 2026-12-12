# Regularity and calibration supplement

The determinant certificate is local in time. This separate calculation extends the regular analytic domain to the manuscript's entire closed clock window [−0.16, 0.0931431588607898] for narrow seed intervals. It does not extend the time-domain check to every seed in the broader determinant certificate.

## Continuous branch

The background variables are H, y = dφ/dt, and shear s. For X = y²/2 and b = 0.003 y³ the evolution denominator obeys the exact identity

    X (1 − g + 0.018 H y + 30 X + 0.000054 X²)
      = X(1 − g + 30 X) + 3 H b + 3 b²/4 = C.

The factor 0.018 H y X is 3 H b and 0.000054 X³ is 3 b²/4. Thus positivity of y and C controls both clock conversion and the two potentially singular denominators. No division by D is required. The excluded homogeneous corrections and fundamental response do not feed the retained harmonic.

Run python shoot.py. In each signed clock step h the script encloses the vector field f over a trial box B and clock hull T. It accepts only if the initial state enclosure plus [0,h] f(T,B), with endpoints ordered, is strictly inside B, and y,C are strictly positive there. By local existence and the first-exit argument the solution stays in B throughout the step. On this analytic domain the degree-19 Taylor polynomial about the left computational endpoint plus h²⁰ times an interval enclosure of the normalized twentieth derivative anywhere on the step contains the endpoint. The latter uses the same power-series recursion with initial clock in T and state in B. Step size and remainder tolerances affect efficiency. Enclosure comes from inclusion and the interval remainder. All accepted steps are joined without gaps, including backward evolution. The final step extends slightly past each required endpoint.

The positive finite y bound and analytic background imply the omitted log-scale integrals are finite and analytic. The tensor, scalar and cubic pairs form a triangular sequence of linear inhomogeneous systems with analytic coefficients on this compact interval, hence each finite initial condition has a unique analytic continuation there. This is regularity of the reduced classical ODE alone. No stability, exterior matching or effective-theory validity is implied.

## Exact 1% target

Let s₀ = 1.772509936512713 × 10⁻⁶ and δ = 5 × 10⁻²¹. At φ = −0.020392528009241486 the script computes 3s(φ)²/ρ(φ) using the explicit energy density. The two initial seeds s₀ ± δ give strictly opposite signs relative to 0.01, with ρ positive throughout the intervening seed enclosure at that slice. The first wider exploratory bracket around the independent estimate missed the upper crossing. The recentered bracket passes both strict comparisons. Continuity gives existence, not uniqueness. For every initial seed in this bracket, the complete time window satisfies y > 0.00015 and C > 9 × 10⁻⁹. Together with the determinant proof, the qualitative interval exclusion applies to this exactly calibrated branch.

Run python domain.py for the two numerical preparations, each covered with radius 3 × 10⁻²². The pinned manuscript routine tensor_state_transport.run uses a numerical root (1.7725104203235656 × 10⁻⁶ on this machine). Its mathematical shear fraction is between 0.01000000551363 and 0.01000000551365. Report this as nominal 1%. The independently implemented seed 1.7725099365126887 × 10⁻⁶ gives an enclosure containing 0.01. Both preparations pass the same window test. The [clock-spread calculation](CLOCK-SPREAD.md) now encloses selected cubic coefficients on the entire exact-root bracket with the other inputs fixed. Preserve archived values and identify the seed in any comparison.
