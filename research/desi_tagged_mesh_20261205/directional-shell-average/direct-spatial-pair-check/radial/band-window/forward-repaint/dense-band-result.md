# Full-mask forward injection reproduces the adjacent-band reversal

On the released southern QSO–LRG mock, full-catalogue cosine and
sine repaints recover all four registered signs at output
(k=0.01105570,h,\mathrm{Mpc}^{-1}). The table compares the
normalized deterministic three-node forward estimate with the
independently sampled exact-kernel pair estimate.

| Input band and order | Forward | Direct pairs | Forward minus pairs |
| --- | ---: | ---: | ---: |
| Lower, QSO first | +0.096887 | +0.096040 | +0.000848 |
| Lower, LRG first | +0.159087 | +0.160025 | −0.000938 |
| Upper, QSO first | −0.538829 | −0.541482 | +0.002654 |
| Upper, LRG first | −0.490821 | −0.490430 | −0.000391 |

The largest registered difference, 0.2654% of the fixed
reference peak, is inside the preregistered tolerance of 2.5%.
All 36 forward and direct-pair point estimates have matching signs.
Across those ordered quadrupole cells, the largest absolute
difference is 1.1337% of the peak. Across those same cells,
replacing three radial nodes with two endpoints changes the
forward calculation by as much as 7.8323% of the peak. At the
four registered cells, the corresponding changes are
+1.9575, +1.7566, −2.8667, and −2.7361 percentage points
for three-node minus endpoint-only forward results.

Each band uses exactly integrated Lagrange weights against
normalized (k^2 dk) and an unrotated order-17 angular rule.
Three new full-mask boundary calculations each evaluated 55
antipodal directions. The two arithmetic midpoint curves are
the archived deterministic values that also supply control means
for the direct pair estimate. The forward estimate does not use
the pair lookup, samples, or control coefficients. Both paths
use the same public mock, mesh, and normalization.

The arithmetic replay binds the raw repaint values, angular
and radial weights, midpoint and direct-pair receipts by content.
The finite angular rule and radial interpolation have no stated
rigorous error bound. Agreement verifies the forward method at
this setting and tolerance. A blinded holdout, likelihood
acceptance, and convergence under finer quadrature remain open.

[Protocol](dense-band-protocol.md) · [Forward result](dense-band-result.json) · [Verified arithmetic](dense-band-summary.json)
