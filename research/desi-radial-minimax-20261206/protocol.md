# Prospective development-mock check of shell-robust allocation

Use released DESI DR1 mock 1, SGC high latitude, random index 0, mesh 96, and the same masks, fixed weights, normalization and public density curves as BigBounce archive cbe6f283769dc326fc9fc3c1e3a07ef608bc6c5c. The same sky is used throughout. Use the archive's full 56-by-32 array only for allocation design.

Estimate three signed field-variance components independently for each of nine shells. Enumerate integer 64-draw allocations with 32 to 56 QSO draws and at least eight LRG draws. Minimize the greatest predicted standard-error ratio across the nine shells, relative to 32/32, with ties broken toward fewer QSO draws. The frozen pilot selects 39 QSO and 25 LRG. It predicts ratios of approximately 0.906 at the first shell and 0.976 at the limiting shell.

Validate only the frozen 39/25 allocation and 32/32 reference using new seed 2026120673. Both use prefixes of the same fresh 39-by-32 crossed bank. A useful result has first-shell SE ratio at or below 0.95 and maximum SE ratio at or below 1.05. Report both ratios and all nine shell ratios whether the criteria pass or fail. Record the same variance estimates and summed paint time. The first shell is the published low-k shell. These are conditional operational criteria, not a survey hypothesis test. The protocol neither reads Air-held identities nor estimates survey covariance.

Require no collisions with any of the three preceding public seed banks, native and bilinear closure below 1e-9 of the fixed peak, and independent pair-difference verification of all 18 allocation-shell cases. Record elapsed CPU execution and report both criteria exactly.
