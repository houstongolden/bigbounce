# Line-of-sight weighting before interlacing

Pro Codex owns the local prototype. Freeze the same published weighted
draws and same physical observer. Evaluate a unit point on each of two
compact TSC grids and apply first-point quadrupole weights at each
grid's physical coordinates before phase aligning and averaging.
Use a direct Fourier sum over the fixed native shell modes.

Pass the native no-interlacing monopole and quadrupole controls and
the native interlaced monopole control on the first public pair at both
96³ and 128³, in both orders, to 1e-9 absolute raw units. The new
interlaced quadrupole must agree under an integer cell shift and a
diagonal half-cell shift that exchanges the subgrids. All four controls
use the existing box with fixed catalogue coordinates.

Only after the controls pass, compute the corrected 128³ minus 96³
difference in order contrast for all 647 fixed public mock-1 draws
at the original box origin. Use the same fixed native denominator and
report the uncertainty of the paired Monte Carlo mean. Compare against
the published original result without overwriting it. This tests the
tagged pair operator, with full survey windows, observational
inference and custody untouched.
