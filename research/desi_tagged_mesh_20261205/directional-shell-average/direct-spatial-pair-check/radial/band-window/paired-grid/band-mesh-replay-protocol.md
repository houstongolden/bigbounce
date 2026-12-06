# Diagnose one unusual coarse-grid cross-seed difference

The frozen paired-grid check has a difference of 4.225 combined
Monte Carlo standard errors from the previous coarse-grid run at
input band index 9, QSO first, output bin index 3. Its sign agrees.
Investigate that exact cell with seed 20261205680, 8,192 new
pilot draws and 32 batches of 8,192 new validation draws. Keep the
same 96³ lookup, four archived deterministic point controls,
transparent normalization and analytic band kernel. Evaluate the
four previously used bands and all three channels at this output
bin. Use the original full-band and restricted-band code paths on
identical small samples to check pair identities, kernels and
coarse adjustment parity. Report this as a selected diagnostic
with no new confirmatory significance family. Preserve the
original comparison and all new batch means.
