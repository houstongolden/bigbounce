# Tile coverage and the southern DESI QSO placement response

Use public development mock1 index zero and the established 96³, nine-shell,
eight-draw experiment. Test the QSO placement change in the southern cap
with the LRG assignment held factorized in both targets. Partition original
QSO random rows by integer coverage NTILE equal to 1, equal to 2, and at
least 3. Keep PHOTSYS×NTILE within the existing conditional models, and
preserve the full regional alpha, row weights, input angular positions,
aligned quantile assignments, and redshift limits. A group field is the
factorized random paint minus the conditioned paint for those same rows.

For each target, project each group's signed field onto the fixed LRG field.
Also project onto the native LRG field and the difference between the native
and factorized LRG random paints. Subtract the mock target from the DR1-FKP
target only after computing these cross projections within each target.
The two reference terms must sum to the reported full response.

Require an exhaustive, disjoint partition and reproduce the archived
quantile hashes. Compare each draw and shell with the archived response
obtained from the difference of the QSO-only and both-factorized cells.
Also compare the sum of the group Fourier fields against independently
painted all-row fields. Require errors below 1e-10 of the native regional peak
for shell checks and below 1e-10 of the maximum all-row Fourier amplitude
for field checks.

The primary shell is SGC low at k=0.007090285099937927 h/Mpc. A majority
concentration finding requires the one-tile group to contribute at least
75% of the total QSO-only response with the same sign. Report its weighted
mass share, and Monte Carlo uncertainty from the paired draws, along with
the opposite-sign SGC high reference at k=0.00508 h/Mpc (nearest registered
shell). The high comparison is contextual. Include all shells in the archive.

The contrast localizes a response in a single realization. Group contributions
combine abundance, weights, angular geometry, and learned redshift placement.
They provide neither a causal tile-depth effect nor survey uncertainty.
