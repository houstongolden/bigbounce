# Exhaustive directional average on two DESI lattice shells

Pro Codex owns this local computation. Reuse the frozen, first-point
two-subgrid estimator and the same released mock-1 QSO/LRG southern
low-latitude random support, weights, observer, bins, and normalization.
No held-out mock data enters this calculation.

At mesh 96 cubed, enumerate every integer mode up to sign with squared
length 10 or 214 in the periodic 9000 Mpc/h box. For each representative
n, evaluate the cosine and sine at both catalogues and sum their ordered
cross responses. The arithmetic mean over representatives is the
expected spectrum for a stationary random field on that discrete shell
with unit total covariance at zero lag. The shells have equal weight per
direction within each radius and no angular weights fit to the survey.

Verify the mode counts independently from all signed coordinates, and
require agreement with archived responses for (3, 1, 0) and (13, 6, 3)
to 1e-10 of the peak in each output channel. Require agreement under
a common rotated cosine/sine basis for each archived direction at the
same tolerance. The scientific comparisons report each channel's
peak-relative response change and RMS directional spread, without a
scientific pass/fail threshold. Fit explicit two-shell mixtures with
unit channel scaling from the exhaustive templates, then compare their
recovery with the two single-direction templates using the same scaling.
These residuals and coefficients are diagnostics of deterministic
template mismatch, with no statistical significance assigned.

Use 96 cubed as the primary comparison and 128 cubed to check mesh
dependence where the same catalogue support fits both meshes. Measure
wall time. This is a two-column discrete angular average for a particular
catalogue mask and fixed estimator. It does not establish the complete
convolved window, continuum angular convergence, survey covariance, or
performance on held-out catalogues.
