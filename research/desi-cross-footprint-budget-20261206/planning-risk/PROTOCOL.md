# DESI conditional planning budget across two public footprints

Use the archived 39-by-32 trial and the fresh 48-by-32 replay on each
public DESI DR1 EZmock 1 footprint. Treat each footprint as fixed and its
two disjoint banks as independently seeded. Consider two stated planning
inputs. The first reuses only the archived trials. The second combines the
two banks by taking the arithmetic mean of their fitted component vectors
within each footprint. The latter has more draws, but the averaging rule
gives equal weight to each bank. Use the pooled median time per tracer for
the pooled scenario. Hold those timings fixed as a budget model.

For each bank, form 4,096 nonparametric bootstrap replicas by resampling the
entire QSO and LRG axes independently with replacement. Preserve all nine
shell values for each selected draw. Use independent random streams for each
bank and footprint. Estimate signed components with the same two-way
ANOVA formula used in the reduction. Keep negative components. For each
replica and allocation n,m, predict the standard-error ratio relative to
that replica's 32/32 variance. Count nonpositive or nonfinite total
variance as a failed replica.

Enumerate integer n,m from 20 to 64 inclusive. Use the same paired
scientific criteria, first-shell ratio at most 0.95 in both footprints
and greatest shell ratio at most 1.05 across all 18 footprint-shell cells.
Estimate the scenario fraction of bootstraps that meet both. For each
of 50%, 80%, 90%, and 95% scenario fractions, find the allocation with the
least worst-footprint relative summed painting time under the fixed
median model. Break ties by higher scenario fraction, fewer total draws
and fewer QSO draws. Report the best passing fraction at no increase in
budget and the fraction for 48/24 under each planning input.

Report scenario precision using empirical Monte Carlo standard errors
only. The fraction is an optimization diagnostic. The crossed bootstrap
need not deliver calibrated coverage, and choosing the winner on the same
replicas adds selection optimism. It does not project elapsed wall time or
fees, or estimate transfer to new mock realizations. No reserved catalog
or new sky enters this calculation.
