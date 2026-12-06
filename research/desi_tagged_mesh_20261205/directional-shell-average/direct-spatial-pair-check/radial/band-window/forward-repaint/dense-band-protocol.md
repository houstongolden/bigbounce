# Full-mask forward check of the two registered finite bands

Repaint the public development mock-1 southern QSO–LRG mask at 96³
using independent full-field cosine-plus-sine injections. Use the
same 96³ normalization, reference peaks, output modes and weights
as the archived direct-pair finite-band run.

The two input bands are the already registered narrow bands in
that run. Use the unrotated order-17 Lebedev angular rule and a
three-node radial quadrature in each band. Radial nodes are its
two endpoints and arithmetic midpoint. Integrate the Lagrange
basis weights against normalized (k^2 dk), not an unweighted
Simpson rule. Repaint the three boundaries shared by the two
bands and reuse the two digest-pinned full-mask midpoint curves.
This forward path uses no spatial-pair lookup, pair samples or
control-variate coefficients, though the midpoint curves also
serve as controls in the separate direct estimator.

At output bin index 4, require all four ordered quadrupole signs
to agree with the previous direct estimator, with the absolute
difference in each central value below 0.025 of the corresponding
fixed reference peak. The tolerance defines this engineering
cross-check, not an angular-tail or continuum error bound.
Report all nine output bins, every primary difference, the
largest quadrupole difference over the 36 cells and the radial
weight verification. Also report how much a two-endpoint
(volume-weighted linear interpolation) rule changes the check.
Treat either approximate quadrature or discrepancy as such.
No new data, held-out realization, likelihood or finer-grid
convergence is tested here.
