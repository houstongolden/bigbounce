# BigBounce development results

## DESI quasar latitude test

[![Observed redshift-cut losses and measured wave response for the two Galactic latitude samples](desi/figure/desi-latitude.png)](desi/README.md)

The observed catalog matches all four archived counts. Limiting it to the redshift range of the published full-shape window and covariance removes 334,008 of 1,190,839 quasars. An identical injected wave has different responses in low- and high-latitude random catalogs. Together these checks establish two reasons to refit the latitude contrast. They do not determine its statistical significance.

- [Catalogs, checksums, reconstruction and revised method](desi/README.md)
- [Observed mode changes when the upper redshift cut changes](desi/observed-modes/README.md)
- [Matched full-row observed and mock power spectra, timings and reproduction](desi/fit-dev/README.md)
- [Measured split-window response and leakage](desi/window/README.md)
- [Paired empirical null design](desi/calibration/README.md) and [externally witnessed execution check](desi/freeze/README.md)

## Continuous curvaton decay

For the chosen field value and decay rate, solving the two-fluid system gives a conversion fNL of −0.32937. The sudden-decay approximation gives −0.08333 at the same rate. The numerical refinements and the initial-slice assumptions are recorded with the code. [Calculation and convergence results](curvaton/README.md)
