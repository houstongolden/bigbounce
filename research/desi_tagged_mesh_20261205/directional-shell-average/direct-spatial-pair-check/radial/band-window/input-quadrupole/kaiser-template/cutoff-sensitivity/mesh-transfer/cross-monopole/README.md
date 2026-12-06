# Input angular power in the DESI cross-monopole

[Protocol](kaiser-monopole-protocol.md) · [Result and interpretation](kaiser-monopole-result.md) ·
[Paired raw data](kaiser-monopole.json) · [Author-review PDF](manuscript-window-transfer/note.pdf)

![Pair-sampling intervals for input anisotropy in the monopole](desi-kaiser-monopole.png)

The experiment shares the original QSO–LRG development mask, fixed
CLASS spectrum, numeric output modes and input-mass reference. Each mesh
uses compensation for both interlaced TSC fields. Sparse Fourier and
pair-swap checks cover all output bins at both meshes. The independent
reduction recovers output P0, separate input-multipole contributions and
P2+P4 leakage from the paired batch arrays.

Replay the calculation with the bound inputs described in the parent
archive and the [Pro launcher](run-kaiser-monopole.sh). The verifier
takes the result JSON and the fixed template JSON from the original
linear-template archive. To rebuild the manuscript, run the archived
build script with the mesh and monopole summary JSON files, then run
pdfLaTeX twice from the manuscript directory.

The existing QSO latitude fit uses different objects and outputs.
This insert relates the methodologies while preserving each claim's scope.

[Published-grid cross-monopole](published-grid/README.md) repeats the
leakage calculation with narrower output shells and 6 Mpc/h cells.
