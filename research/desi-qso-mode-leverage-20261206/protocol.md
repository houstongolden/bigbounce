# Fourier mode leverage in the southern DESI placement response

On the Pro, use the assigned DR1 EZmock dark v1 mock1 random 0 and the
published tile-attribution recipe at 7d06750d2312fbe4b6bb79132fc906a118ba46da.
Freeze the complete regional alpha, 96³ mesh, grid compensation, eight paired
draws, two references and tile labels. Assess the published low-latitude
shell at 0.007090285099937927 h/Mpc and contextual high-latitude shell at
0.0050829259 h/Mpc. Use only the fixed LRG projection.

Treat k and −k as one pair in the real FFT. For each draw, subtract the
mock-curve projection from the DR1-FKP projection. Report each pair's
signed contribution to the full shell mean in percentage points of the
native regional peak. Check the sum against the archived shell estimate
for each draw and each tile group. Require a relative-to-native-peak
closure error of at most 1e-10 and reproduce the parent quantile hashes.

The primary test removes each pair in turn, using the remaining mode count
in the mean and keeping the native peak as the common scale. The low-latitude
response passes the test if every deletion preserves its sign and at least
half its absolute eight-draw mean. As secondary diagnostics, report the
largest three absolute contributions as a share of total absolute pair
contribution, the signs of the eight-draw means, and the range of the
two-or-more-tile contribution fraction after pair deletion. The share is
signed and can exceed one. The high-latitude shell provides context.

These are deterministic deletion diagnostics on one correlated Fourier
field. Pairs are not independent replicates. The diagnostic does not
calibrate a survey covariance, correct the radial integral constraint,
or use Air's held-out inputs.
