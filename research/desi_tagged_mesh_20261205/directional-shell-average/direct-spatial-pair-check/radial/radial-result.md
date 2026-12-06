# The fixed-mask quadrupole changes sign across input radii

At fixed output (k=0.01105570,h,mathrm{Mpc}^{-1}), both
ordered quadrupoles are positive at input (k=0.00921279) and
negative at (k=0.01021279,h,mathrm{Mpc}^{-1}). The sign
therefore depends on the input wavenumber on this development
mask. The sampled endpoints bracket at least one zero for each
tracer order, since the pair-weighted sum of spherical Bessel
kernels is continuous in input wavenumber. The calculation does
not determine the location or number of zeros between them.

| Input (k) ((h,mathrm{Mpc}^{-1})) | QSO first | LRG first |
| ---: | ---: | ---: |
| 0.00220769 | −0.54806 | +0.11194 |
| 0.00921279 | +0.11720 | +0.17910 |
| 0.01021279 | −0.54633 | −0.49425 |
| 0.01121279 | −0.87865 | −0.85483 |

The approximate joint 95% pair-Monte-Carlo intervals at the
two bracketing radii are [0.11460, 0.11980] and
[−0.54999, −0.54268] for QSO first, and [0.17732, 0.18088]
and [−0.49737, −0.49113] for LRG first. Each response uses
the fixed order-17 peak for its channel at the anchor radius.

Across the complete four-radius by nine-bin matrix, 71 of 72
ordered quadrupole signs are resolved. Seventeen of the 18
fixed-output-bin and tracer-order combinations have at least
one pair of input radii with opposite resolved signs. The
exception is QSO first at output (k=0.01902830). The only
unresolved cell is QSO first at input (k=0.01021279),
output (k=0.00508293), with interval [−0.00749, 0.00700].
The previously unresolved QSO-first cell at output
(k=0.01704099) is positive in these fresh draws
with interval [0.00036, 0.00541]. Its earlier interval
crossed zero, which is compatible with this small estimate.

All resolved signs agree with the finite order-17 rule.
Eleven of its point predictions lie outside their simultaneous
intervals. The largest absolute quadrupole point-estimate
discrepancy from that rule is 1.376% of a fixed reference peak.
These discrepancies do not bound the quadrature error
at other input radii. The largest difference from the earlier
one-radius run at the anchor is 1.45 combined Monte Carlo
standard errors across the 27 cells.

The 108-cell covariance describes variation due to sampling
pairs from the fixed mask. With 32 batches its rank is at most
31. The 72 quadrupole intervals use a Bonferroni-adjusted
Student t multiplier for approximate joint coverage.
No monopole intervals enter that family. The design uses
one released mock-1 mask and a 96³ mesh. A blinded holdout,
mesh replication and a radial matrix integrated over finite
input bins remain separate tests.

The three new deterministic references ran on the Pro CPU
in 325.08 seconds total. The full pair estimate took 119.11
seconds on the same MacBook Pro. The exhaustive small-catalogue
normalization and control check agrees within (2.57\times10^{-16}).
Across the real-mask cells, the maximum difference between the
sampled finite control and its deterministic reference is 1.75
marginal Monte Carlo standard errors.

[Raw result](radial-profile.json) · [Verifier summary](radial-summary.json) · [Methods reviews](radial-review.md)
