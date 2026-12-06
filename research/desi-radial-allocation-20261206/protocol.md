# Prospective test of an unequal radial Monte Carlo allocation

Use public DESI DR1 mock 1, SGC high latitude, index 0 only. Freeze the
catalogues, two radial curves, row weights, geometry, nine shells, compensation,
and native normalization from the released crossed-seed packet. Choose the
lowest shell at k = 0.0031595919 h/Mpc for the primary check before the new
draws. Leave all Air-held realizations outside this analysis.

Generate a new seed bank of 56 QSO draws and 32 LRG draws. Use seed
2026120671 and separate SeedSequence branches for tracer and draw index.
Within each tracer draw, keep common uniforms between counts and FKP.
Evaluate two nested allocations at 64 draw vectors each. The balanced
allocation uses the first 32 QSO and all 32 LRG draws. The QSO-heavy
allocation uses all 56 QSO and the first eight LRG draws. Each vector paints
both arms. The two alternatives share indices and their differences are
paired Monte Carlo diagnostics.

For each allocation report the full crossed mean. Estimate variance of the
grand mean as the QSO component divided by QSO draws, plus the LRG component
divided by LRG draws, plus the interaction divided by their product. Estimate
the field components using balanced rectangular residual mean squares and
retain negative finite-sample components. Compare the estimated error with a
separate-axis bootstrap as a sensitivity check. Report draw/paint wall times
summed by allocation and record total elapsed work. The fixed draw count
makes a paint-budget comparison. The timing also tests whether draw counts
are a good proxy for machine time.

The earlier 16-by-16 pilot predicts about a 24% reduction in the primary
shell's Monte Carlo standard error at this allocation. The primary success
criterion is a new error ratio below 0.90, with both allocated means within
10 percentage points of each other in the fixed native-peak units. Record
all nine shells, including any shell where the QSO-heavy allocation is worse.
The primary criterion is conditional on this mock, radial models and weight
convention. It makes no claim about survey errors or coverage over new skies.

Require native spectrum agreement below 1e-9 of its peak, disjoint seed
fingerprints from the earlier pilot, and bilinear grand-mean closure below
1e-9 of the peak for both arms and allocations. Independently reduce the raw
surface through distinct two-by-two cell differences.
