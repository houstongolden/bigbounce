# One spherical input radius across nine output bins

This follows the independent replication at the fixed centroid.
Use the same masks, order-17 control, 96³ grid, input radius, pair
probabilities and seven-table method. Include all nine archived output
bins. Freeze a new seed of 20261205676 before drawing any pairs.
Use the same 4096 pilot and 32 × 2048 validation draws across bins.
Fit each control coefficient on that common pilot and freeze it
before the validation batches. Shared pairs preserve bin-to-bin
Monte Carlo covariance.

Report all 18 ordered quadrupole cells including any failure to
resolve the sign. Use a Bonferroni-adjusted t multiplier over all 18
cells for approximate joint 95% pair-Monte-Carlo coverage. Report the
largest discrepancy between the exact angular-kernel estimate and the
order-17 approximation in units of each channel's fixed reference peak.
Preserve the joint batch draws and report the resulting precision
conditional on the same released mock-1 masks. The sole radial input
is fixed and the window is not a full survey covariance.
