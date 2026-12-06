# Fixed-mask finite-band DESI window

Average isotropic input power over uniform Fourier volume, with radial
measure (k^2,dk). Use the original 96³ southern DR1 mock-1 QSO–LRG
mask, normalizations, endpoint convention and nine output bins.

Primary endpoints are the two quadrupoles at the registered output
centroid 0.011055702375346097 h/Mpc for two adjacent width-.001 input
bands centered at (K-.001) and (K), where
(K=2\pi\sqrt{214}/9000). The dividing edge is (K-.0005).
Use approximate 95% joint Bonferroni–t intervals over these four
predeclared cells. A sign change requires opposite intervals away
from zero for the same tracer order. It concerns band averages
conditional on the fixed mask.

Also compute the complete nine-by-nine map with input bands
[.002,.004], [.004,.006], …, [.018,.020] h/Mpc, and the narrow
third band centered at (K+.001). Report a separate approximate
95% simultaneous family over all 216 quadrupole cells for the
12 input bands by nine outputs and both orders. Always report
unresolved cells and keep the full Monte Carlo covariance. The
normalized monopoles are stored but excluded from the sign tests.

Use 8,192 pilot pairs, 32 validation batches of 4,096 pairs, and seed
20261205678. Share draws across all input and output bins. Fit fixed
linear coefficients on the disjoint pilot using the four old
finite-angular point controls with separately known, digest-pinned
means. The exact target is the band integral of the spherical sinc
for each physical, unwrapped pair separation. The controls change
variance only. Test a coincident pair, the thin-band limit, and
independent numerical integration against the analytic kernel.
