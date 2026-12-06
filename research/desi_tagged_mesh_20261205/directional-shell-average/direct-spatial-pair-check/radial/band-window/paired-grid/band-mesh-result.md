# The finite-band reversal survives refinement to 128³

Both tracer orders remain positive for the lower adjacent input
band [0.00871279, 0.00971279] and negative for the upper band
[0.00971279, 0.01071279] at fixed output (k=0.01105570), with
all wavenumbers in (h,\mathrm{Mpc}^{-1}). The finer-grid
result follows the same sign pattern as the 96³ result for
all 24 tested ordered quadrupole cells.

| Input band | 128³ QSO first | 128³ LRG first |
| --- | ---: | ---: |
| Lower | [0.110589, 0.115652] | [0.153540, 0.157991] |
| Upper | [−0.530215, −0.524841] | [−0.494461, −0.490240] |

Intervals use the four preregistered quadrupole cells, with
approximate joint 95% coverage over pair draws. Responses use
the same fixed reference peaks as the 96³ run.

The finer mesh changes QSO-first amplitudes by +1.691 and +1.461
percentage points of the fixed peak in the lower and upper
narrow bands. The corresponding LRG-first changes are −0.392
and −0.114 points. The simultaneous intervals for these changes,
using all 24 tested cells, are [1.403, 1.978], [1.211, 1.712],
[−0.606, −0.178], and [−0.302, 0.073] points, respectively.
Of the 24 intervals, 22 exclude zero. The strongest conclusion
is sign stability across these two grids coupled with measurable
amplitude dependence. There was no prespecified mesh-equivalence
tolerance and two meshes cannot establish a continuum-grid limit.

Sparse Fourier and independent dense repaint checks on weighted
synthetic pairs agree with the 128³ lookup to 3.28e-15 or better
in absolute units. A real-mask 128³ repaint for the archived
single direction (13, 6, 3) reproduces the prior curve exactly
in the serialized results. This checks binding and the operator
for that direction. The finite-band estimates themselves come
from exact angular integration of the physical pair kernel.

The paired run used 131,072 validation pairs, common across meshes,
bands and bins, with a separate 8,192-pair pilot. It took 113.97
seconds on the Pro CPU. Independent Codex/Astra recomputed the
finer-grid signs and mesh changes from the shared batches.
The data remain one released development mask, and these
uncertainties are entirely conditional on the fixed mask.

[Protocol](band-mesh-protocol.md) · [Raw paired batches](band-mesh.json) · [Independent reduction](band-mesh-summary.json)

## Precision flag at the neighboring output bin

For QSO first in the lower narrow band at neighboring output
(k=0.00908094,h,mathrm{Mpc}^{-1}), the two independent 96³
runs gave −1.248050 and −1.244894. The difference is 0.003157,
or 4.225 combined Monte Carlo standard errors. Their negative
sign is consistent, but this amplitude discrepancy matters
for claims about numerical precision.

The original full-band and new restricted-band paths gave
identical pair positions, matched kernels, and identical pilot
coefficients on common-draw checks. A third seed with 262,144
fresh validation pairs gave −1.246528, between the preceding
estimates and roughly 2.3 combined standard errors from each.
The diagnostic did not identify the reason for the spread.
This cell was selected after observing its discrepancy,
so the replay carries no new confirmatory significance claim.
It took 40.52 seconds on the Pro CPU. The registered sign test
uses a different output bin.

[Replay protocol](band-mesh-replay-protocol.md) ·
[Replay batches](band-mesh-replay.json) ·
[Cross-seed comparison](band-mesh-replay-summary.json)
