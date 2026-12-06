# Input-quadrupole response with symmetric local sight lines

Use the same released DESI mock-1 southern low QSO–LRG mask, 96³
interlaced estimator, frozen native normalization, channel reference
peaks, nine output bins and two adjacent narrow input bands as the
existing monopole-input result. The two separately observed output P2
orders retain their original assignment-cell endpoint definitions.

Define the input P2 term using one Legendre polynomial at the physical
observer direction of each actual catalogue object. Average the two
endpoint prescriptions equally. Input amplitude is a coefficient of
P2(mu), without a factor of five. This linear kernel column is a
defined diagnostic rather than a complete positive covariance model.

For each spatial pair `s=x_Q-x_L`, the normalized orientation
average is `-j2(k|s|) P2(shat dot xhat_T)` for input endpoint T.
Set coincident-pair contributions to zero. Integrate radially against
normalized `k² dk` with order-32 Gauss–Legendre and verify against
order 96 on a fixed separation grid including zero. Check the angular
formula by independent high-order spherical averaging.

Construct the two-center control expectations by independently
painting cos/sin fields for each angular node and modulating only the
selected catalogue endpoint. Use order-17 antipodal directions, the
same as the monopole controls. The direct pair calculation uses
the exact angular formula. Use all nine output bins and compute both
endpoint-input responses and their symmetric average on common
pair draws. Use 8,192 pilot pairs and 32 batches of 4,096 validation
pairs with seed 20261205681. Use the two deterministic P2 point controls
and the old four monopole point controls. Fit coefficients only on
the disjoint pilot. Save raw batches and report the two P2 output
orders at the registered bin as the four-cell primary sign family
for symmetric input, with approximate joint 95% Bonferroni t
intervals. Report a separate 36-cell family across all outputs.

Compare to the archived P0-input column using common fixed
response units, and report the algebraic cancellation amplitude
of the input P2/P0 ratio at the registered output where its
quadrupole coefficient is resolved. This is a linear response
diagnostic. It does not assume a value of that input ratio in
the real survey or complete the physical wide-angle model.
