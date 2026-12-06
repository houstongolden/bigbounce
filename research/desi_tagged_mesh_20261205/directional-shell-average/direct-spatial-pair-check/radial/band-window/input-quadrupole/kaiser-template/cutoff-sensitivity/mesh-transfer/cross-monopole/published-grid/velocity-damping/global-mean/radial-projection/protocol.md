# Fixed redshift-bin radial projection on the DESI development cross-mask

Use the same public southern low-latitude QSO–LRG development selections,
interlaced TSC grid, frozen template, three output shells and paired draws
as the global-mean control. Keep both model cutoffs (0.020 and 0.080 h/Mpc)
and dispersions (0,0), (6,3), and (10,10) Mpc/h. Keep the original
normalization and shot-noise treatment fixed.

Project out the weighted constant separately within fixed redshift bins
for each tracer. Compare three bins of width 0.10 and six of width 0.05
from z=0.8 to z=1.1 with the existing single global bin. Edges map to
comoving radii using the same catalogue conversion. Weighted mean estimates use all
catalogue randoms in each radial bin. The two finer designs are nested
and their global means must reproduce the all-catalogue mean.

At each output shell report the total and anisotropic changes relative to
global subtraction, the six-minus-three-bin contrast, and the broadband
damping differences within each partition. The absolute input- and
output-window calculations are conditional on one development mask.
The paired integration intervals do not estimate survey covariance.
This deterministic binned radial-selection proxy is separate from the
DESI mock-calibrated redshift shuffle, imaging corrections and blinded
transfer. No reserved catalogue is opened.
