# Paper 1A companion text and stability check

The canonical manuscript at the inspected main revision retains a sign
argument for the direct homogeneous scalar gap equation. The appendix's
regulated NJL diagnostic keeps its stated projection and cutoff. The
background-current calculation below is a separate check of a possible
vector or axial extension. [Inspected manuscript](https://github.com/houstongolden/bigbounce/blob/13ee4a99ed254544d4a3de51124e141c61f0a7c6/arxiv/paper1a_ech_nogo.tex#L4872)

## Proposed companion text

A constant commuting chiral shift in the free massless Euclidean determinant
has a quadratic response under canonical cutoffs. Its coefficient changes
with the geometry of the cutoff and vanishes when each cutoff is defined
on the shifted kinetic momentum. With a common Dirac mass and opposite
chiral shifts, subtracting the common vector response cancels the shared
quadratic term. The axial remainder has a mass-dependent logarithm and a
scheme-dependent finite part. At an imposed real axial field of magnitude
$b=m$ the lower Dirac branch touches zero. The associated contribution to
minus the log determinant scales as $(b-m)^{7/2}$ from above. A dynamical
torsion claim requires the matched auxiliary-field potential and a
self-consistent stationary solution with an independently checked stability
criterion. [Massless response](REPORT.md) ·
[Massive subtraction](cutoff-matching/REPORT.md) ·
[Threshold and figure](axial-threshold/REPORT.md)

## What the threshold contributes to a stability test

The displayed spectral term and its first three derivatives vanish at the
touching point. In particular its first derivative is $O((b-m)^{5/2})$ and
its second derivative is $O((b-m)^{3/2})$ on the nodal side. A stationary
solution exactly at the touching point would require the derivative of the
analytic matched potential to vanish there. The curvature at that point
would equal the curvature of the analytic matched potential. Since the
spectral term is positive in the minus-log-determinant convention, it cannot
supply a lowering of the potential relative to the analytic continuation
from the gapped side.

For an actual ECH comparison, derive the quadratic Hubbard–Stratonovich term
and its contour from the same contact interaction and field normalization as
the manuscript. Evaluate the full matched potential at $b=0$, at the
touching point and at any stationary candidate. A negative radial
curvature is sufficient to reject a candidate. A positive radial curvature
still leaves fluctuations in other allowed channels to check.
