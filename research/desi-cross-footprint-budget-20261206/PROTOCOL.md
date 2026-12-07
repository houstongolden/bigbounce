# DESI radial allocation at a matched painting-time budget

Use the archived crossed draw banks for the northern and southern
high-latitude footprints of public DR1 EZmock 1 as design data. For each
footprint, estimate the signed QSO, LRG and interaction components from its
39×32 bank, and use the median single-draw painting time for each tracer.
Predict variance at integer allocation (n,m) as A/n+B/m+C/(nm) and cost
as n×median QSO seconds+m×median LRG seconds. Normalize each footprint
to its own predicted 32/32 variance and painting cost.

Enumerate n and m from 20 to 48 inclusive. Keep allocations with predicted
painting time no greater than 32/32 in both footprints, positive variance
in all shells and maximum predicted SE ratio no greater than 1.05 across the
18 footprint-shell combinations. Select the allocation with the lowest
worst-footprint first-shell SE ratio. Break ties by lower greatest
shell-wise ratio, lower greatest relative painting time, fewer total draws,
and then fewer QSO draws. The design predicts transfer if the winner's
worst first-shell SE ratio is at most 0.95. If the balanced allocation
wins, report that the design did not support a reallocation.

Freeze the chosen split before painting. Use fresh seeds 2026120781 (north)
and 2026120782 (south) and verify the draw hashes are disjoint across both
banks and the archived pilot, design and two footprint banks. Use a crossed
bank covering the larger draw count of each tracer, and paired prefixes for
the chosen and balanced allocations. Require positive same-footprint variance
estimates, native-spectrum closure, a direct two-by-two interaction check,
first-shell SE ratio at most 0.95 in both footprints, and all 18 shell
ratios at most 1.05. Report measured relative summed painting time as a
separate budget check, with threshold 1.00 under the same paired prefixes.
Exclude setup, I/O and pair cross-products from painting time. Report
conditional diagnostics only. Treat each footprint as fixed, without
estimating survey variance or covariance between cosmological realizations.
The two development footprints are part of a single public mock. Do not
open Air-held mocks.
