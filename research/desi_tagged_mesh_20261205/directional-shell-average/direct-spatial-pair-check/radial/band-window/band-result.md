# The DESI sign reversal survives finite input-band averaging

At output (k=0.01105570,h,mathrm{Mpc}^{-1}), the
QSO-first and LRG-first quadrupoles are positive for input
band [0.00871279, 0.00971279] and negative for input band
[0.00971279, 0.01071279] in the same units. The estimates are
volume-weighted averages of the exact spherical response of
one fixed development mask. The two adjacent band averages
imply a zero somewhere in their union by continuity. They
do not determine the direction of the response at the shared edge.

| Input band | QSO first | LRG first |
| --- | ---: | ---: |
| Lower, 0.00871279 to 0.00971279 | [0.095015, 0.097064] | [0.159127, 0.160923] |
| Upper, 0.00971279 to 0.01071279 | [−0.543033, −0.539932] | [−0.491924, −0.488936] |

These are the four predeclared approximate joint 95% pair-Monte-Carlo
intervals, in units of each channel's fixed reference peak. Both
reversals also survive the separate interval family over 216 ordered
quadrupole cells. On the wider grid, the same output bin has both
orders positive for the input band [0.008, 0.010] and negative for
[0.010, 0.012] in the 216-cell family.

The nine-by-nine finite-band map resolves 143 of its 162 quadrupole
signs, with 73 QSO-first and 70 LRG-first. It leaves 19 unresolved.
Across all twelve input bands, including the three narrow bands,
196 signs resolve among 216. All output monopoles are retained
in the machine-readable result. The input is isotropic monopole
power, and the result gives monopole-to-monopole and monopole-to-
quadrupole responses. Anisotropic input multipoles and the
full multipole-mixing window are separate calculations.

The estimator used 8,192 independent pilot pairs and 131,072
validation pairs in 32 common batches. The analytic kernel agrees
with independent 64-node Gauss–Legendre integration to a maximum
absolute error of 1.34e-15 over 303 separations up to 16,000 Mpc/h.
The matrix includes a 324×324 mean Monte Carlo covariance with
rank at most 31. This covariance describes integration precision,
and has no survey or mock-to-mock variance component. The local
CPU run took 194.86 seconds. An independent Codex/Astra check
recomputed the primary intervals and the broad-grid sign counts
from the raw batches.

The released mock-1 mask, 96³ mesh, and fixed estimator delimit
the result. Testing the actual data and covariance in a likelihood
requires blinded held-out replay, more meshes, independent mock
injection-recovery and validation of the actual selection and
weights. These data were not used for a cosmological inference.
