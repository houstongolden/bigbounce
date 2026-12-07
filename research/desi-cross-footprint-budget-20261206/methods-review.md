Provider: Claude Code, first-party OAuth
Model: claude-sonnet-5-5

# Methods review (pre-results, nothing run)

## Design risks and fixes

**1. Signed variance components**
- Moment (ANOVA) estimators can go negative. Keep them signed and don't truncate.
- Report each component's interval, since the optimizer is sensitive to sign and size.
- Define what a predicted SE ratio means when a plug-in variance for an allocation is ≤ 0. Prefer propagating uncertainty over a point plug-in.
- State the variance formula explicitly, e.g. `σ²_row/a + σ²_col/b + σ²_int/(ab)`, and say which axis is the tracer draw.

**2. Allocation search**
- Enumerate the integer grid exhaustively rather than rounding a continuous optimum. Pre-declare tie-breaks, e.g. lowest cost, then closest to the baseline.
- The 5% guard across 9 shells × 2 footprints is a bank of constraints estimated from the same noisy components. The winner will likely sit on the boundary, where selection bias (winner's curse) makes the plug-in optimistic.
- Add a margin, or require the constraints to hold at an uncertainty-adjusted bound (e.g. bootstrap upper quantile). Otherwise a replay "failure" is close to a coin flip.
- Optimizing only first-shell is a narrow objective. Report the full shell profile for the chosen allocation.

**3. Replay**
- Estimation and replay draws must be disjoint and independent. Fix seeds and the split before looking at anything.
- With a limited replay count, the empirical SE ratio is itself noisy, probably more than 5%. Treat replay as consistency or equivalence with a declared tolerance and interval, not a hard pass/fail on 5%.

**4. Nested prefixes**
- Prefixes of one sequence are strongly correlated, so they show stability and convergence, not independent confirmation.
- Prefix order matters. Pre-declare it, or average over random orderings.
- Don't read prefix agreement as evidence about the fresh-draw replay.

**5. Resampling both axes jointly**
- Resampling rows and columns independently (pigeonhole style) is the right structure for crossed data, but it is known to bias components, typically inflating the interaction and residual terms. Apply a bias correction or calibrate it by simulation.
- Do it per footprint. If the footprints share seeds or tracer draws, they are dependent, so the minimax statistic needs joint resampling across footprints. Otherwise its interval is wrong.
- Pick one scheme and declare it:
  - **Stratified by fixed prefixes** preserves block structure and answers "is the estimate stable within these blocks?"
  - **Exchangeable assignment to prefixes** (permutation) tests whether prefix label carries any information. It is valid only if draw order carries no structure, such as sequential-seed correlation or any dependence on draw index.
- I'd use the permutation for the prefix question and the pigeonhole bootstrap for intervals, kept clearly separate.

**6. Cost**
- Median paint time per tracer predicts a typical unit, but total cost follows the mean. Heavy tails, fixed per-catalog or per-seed overhead, I/O, memory pressure, caching, and parallel efficiency all break a linear per-tracer model.
- Cost may depend on clustering and density, so it can differ by footprint. Keep separate cost models per footprint.
- State whether treatment and control are painted separately (2×) or share work. This decides what "paired paint cost" means.
- Test measured paired cost separately: randomize run order, warm caches consistently, record wall and CPU time, and use a paired interval on the cost ratio (non-inferiority with a declared margin). Keep it distinct from the variance claim.
- The "no greater cost" rule on estimates alone can pass an allocation that is more expensive in practice. Check measured cost for it.

## What passes justify scientifically
- **Supported:** variance and cost of this contrast estimator for this mock, these two footprints, and this treatment.
- **Not supported:** claims about bias or accuracy of the treatment, other footprints (two is not a population), or real DESI data (completeness, fiber assignment, systematics).
- **Conditional on one mock:** crossed tracer draws sample paint and tracer noise, not the underlying field's sample variance. The SEs are therefore conditional on that single realization.
- The shells are correlated, so nine "passes" are not nine independent confirmations.

## Recommendations
1. Pre-register the draw split, seeds, objective, tie-breaks, tolerances, negative-component handling, and which resampling scheme answers which question.
2. Replace the point-estimate constraints with uncertainty-adjusted ones, or add a safety margin.
3. Report intervals and effect sizes for the replay and the cost test, not binary passes.
4. Run the cost test as its own pre-specified analysis, with mean and total cost alongside the median.
5. Check dependence between footprints before choosing per-footprint versus joint resampling.
6. Calibrate the bootstrap with a simulated check where the true components are known.
7. Keep conclusions scoped to variance and cost efficiency on this development mock.
