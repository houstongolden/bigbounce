# Continuous-direction test at fixed DESI input wavelength

Pro owns this isolated follow-up. Use the same released mock-1 QSO and
LRG southern low-latitude random support and the same frozen first-point
two-subgrid operator on a 96³ grid. Fix the input radius to
2π √214 / 9000 h/Mpc and the primary output centroid to
0.011055702375346097 h/Mpc. No data split, weights, radial bin, tracer
order, coordinate origin, or physical wavelength changes.

Compare the original representative and exact integer-shell mean to
Lebedev orders 11, 17, and order 17 rotated by 0.731 radians about
(1,2,3). Report signed responses for each tracer order and the monopole.
Each Lebedev antipodal pair contributes one cosine-plus-sine transfer
at weight 2w/(4π). The rotated-grid and order changes report angular
sensitivity. The 17 rule is the reference for normalization, with its
peak absolute response used separately for each channel.

Check weights, covariance of unit directions, the representative
archive response, and the analytic short-separation spherical average
sin(kr)/(kr). Report the same analytic comparison at longer separations
to expose the limits of finite angular integration. No analytic pair
test provides a uniform error bound for the survey.

The signed finding is stable among the evaluated rules if the two
quadrupoles' signs agree at the registered output bin and the maximum
observed angular variation there is smaller than the reference
response's absolute distance from zero. Treat that comparison as
a sensitivity check. It does not bound all quadrature error.
If needed, select a higher positive-weight rule using the same
predeclared output bin. Treat stronger radial convergence,
wide-angle modelling, survey covariance, and held-out mock validation
as separate work.
