# Four input radii and nine output bins on the released mock

Use the publicly released southern mock-1 QSO–LRG random selections,
fixed low angular-latitude mask, 96³ mesh, original endpoint LOS and
the previously archived weight and tracer normalizations. Keep the
same three fixed channel peaks from the anchored order-17 reference.

Evaluate four physical input radii in h/Mpc, in increasing order:
the archived low lattice radius (2\pi\sqrt{10}/9000), the registered
high radius minus 0.001, the registered high radius
(2\pi\sqrt{214}/9000), and the registered radius plus 0.001.
Include all nine previously registered output bins and both P2 orders.
These point evaluations do not approximate a finite-width input bin.

Construct the finite-rule expectations with the unrotated order-17
dense repaint on the new radii. Reuse the hash-pinned finite-rule
expectation at the anchor. The direct estimator uses the exact
spherical Bessel kernel at every radius. Sample common pairs across
all radii and output bins. Seed 20261205677, 4,096 pilot pairs and
32 groups of 2,048 validation pairs. Fit control coefficients on
the pilot only. Use one common validation stream across the array.
Freeze this protocol before evaluating the registered radii.

Save all 108 response cells, their shared-draw covariance and
32 batch matrices. Report approximate 95% joint pair-Monte-Carlo
intervals over all 72 ordered quadrupole signs. Treat zero crossings
as unresolved. Record sign differences across radii only where
both cells exclude zero. Compare the anchor column with the earlier
independent one-radius run without conditioning the new estimates
on it. This is a conditional development-mask calculation and
does not establish survey or holdout significance.
