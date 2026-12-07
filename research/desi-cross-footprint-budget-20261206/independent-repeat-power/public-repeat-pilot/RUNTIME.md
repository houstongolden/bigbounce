# Runtime and replay

Pro used a single CPU rank with one OpenBLAS and OpenMP thread. Python 3.12.12, NumPy 2.5.5, Astropy 8.0.3, mpi4py 4.1.2, and Open MPI 5.0.11. The bound MPI library SHA-256 is `e3ab024a4a48bd85b5b7f887bf26a33f56189d6df0352f2185ae0662ce02cccf`.

The first attempt used MPICH against FFT and particle mesh extensions compiled for Open MPI. It aborted before recording a bank. A one-particle mesh mass check passed before restarting with Open MPI. The four planned seeds and archived science inputs were unchanged.

Prepare the pinned painter using the archived [prepare-replay script](../../paired-prefix-futility/prepare-replay.sh) and its adjacent frozen protocol, hash list and original trial driver. Use the exact four QSO and four LRG files specified by the prepared manifests and the earlier public painter. The archived file paths are validated case by case. All FITS and radial input digests are checked prior to painting, and the output retains the public draw identity and both numeric closure residuals.

Replay the reduction offline with NumPy and the immutable fourteen historical banks extracted using the [parent replay script](../replay.sh). Pass this directory's `banks` and the historical trial directory as arguments to `reduce.py`. Pass the resulting JSON, banks directory and historical trial directory to `verify.mjs` for the independent Node reduction. Per-draw timing measurements remain observations from the original run.
