# Direct spatial-pair check of the spherical DESI window

Pro owns this development-only check. Keep the released mock-1 QSO and
LRG southern low-latitude sample, input radius 0.010213 h/Mpc,
registered output centroid 0.011055702375346097 h/Mpc, local LOS,
96³ grid, compensation and pair normalization unchanged. Reuse only
the unrotated order-17 catalogue angular mean as a known control.

At each sampled pair, compute the exact discrete, interlaced transfer
coefficient for the registered Fourier bin. Use seven Fourier
correlation tables on the half-cell lattice. Their values are the
real output-bin mode averages of the compensated weight multiplied
by either 1 or one of the six symmetric wavevector products. The
two TSC subgrids contribute 54 points per object with each grid's
weight divided by two. Contract the tables with both stencils and
the physical LOS of the first tracer in each order.

Require agreement with the previous direct Fourier stencil for the
three channels, including a close pair, separated pairs, reversed
orders and swapped subgrid parity. An independent synthetic dense
repaint checks the transfer under constant angular phase.

Sample catalogue objects independently with probabilities proportional
to their positive normalized weights. Multiplying their expected
unweighted pair statistic by the two weight sums divided by the
frozen normalization recovers the desired weighted sum. The spatial
correlation for uniform directions is exactly sin(kr)/(kr).
Estimate a control coefficient from 4096 independent pilot draws
using the frozen order-17 rule in place of sinc. Freeze that
coefficient before evaluating 32 independent batches of 2048 pairs.
Record raw and adjusted point estimates, standard errors and batch
variation. Report approximate Bonferroni 95% simultaneous intervals
for the two quadrupoles using a Student t critical value on the
independent batch means. The registered sign is resolved by this
pair estimate if both simultaneous intervals lie below zero.
These intervals cover pair Monte Carlo noise conditional on one
development mask. They do not measure survey covariance.

Report observed runtime, variance reduction and effective sample
size requirements under the pilot variance and observed signal.
This check opens no held-out mock or observational fit. The broader
wide-angle and radial window remain separate.
