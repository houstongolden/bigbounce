# Mean subtraction in the DESI development cross-monopole

Use only the public development mask and the frozen velocity-damping pair
draws. At each selected Fourier mode, project out each tracer's own
weighted constant before forming the real cross-product. Retain the fixed
native normalization and both interlaced TSC assignment phases. Compare
to the original uncentered estimator in the three 0.001 h/Mpc output
shells, using both input cutoffs (0.020 and 0.080 h/Mpc) and dispersions
(QSO, LRG) (0,0), (6,3), and (10,10) Mpc/h. Evaluate both the total
convolved spectrum and the anisotropic input contribution.

For the selected modes, evaluate each entire catalogue's weighted assignment
mean by Fourier transforming a two-dimensional transverse mesh at every
required longitudinal mode. Verify the means against independent direct
assignment sums on a manufactured catalogue, verify a manufactured
projected cross-power, and test exact DC cancellation. Compare uncentered
anisotropic estimates with the archived frozen batches. Use the existing
pilot-only controls and exact uncentered point-control means for variance
reduction. Form simultaneous intervals over the absolute centered
responses, paired centered-minus-original changes, and the change of each
damped response relative to its undamped centered baseline.

This isolates the weighted global mean constraint on one development mask.
It fixes the cross normalization, adds no new shot noise model and does not
model the radial redshift-shuffle or imaging-systematic constraints. It
does not use a mock ensemble, estimate observed PNG, or open any reserved
data.
