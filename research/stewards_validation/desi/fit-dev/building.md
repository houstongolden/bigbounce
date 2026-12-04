# Private Apple Silicon CPU source build

The official conda-forge osx-arm64 micromamba 2.10.0 archive SHA256 matches acef4eaab19ec2174ad5a449e5aad981ca326270db819502ff096a92fc31caa6. All non-Python runtime tools are in the private mpi-prefix. Open MPI 5.0.11 passed mpi4py runtime identification. From fit-dev with the existing Python 3.12 venv and pypower installation:

    mkdir -p build-tmp cache bin
    . ./build-env.sh
    curl -fsSL https://api.anaconda.org/download/conda-forge/micromamba/2.10.0/osx-arm64/micromamba-2.10.0-0.tar.bz2 -o build-tmp/mamba.tar.bz2
    echo 'acef4eaab19ec2174ad5a449e5aad981ca326270db819502ff096a92fc31caa6  build-tmp/mamba.tar.bz2' | shasum -a 256 -c -
    tar -xjf build-tmp/mamba.tar.bz2 bin/micromamba
    bin/micromamba create -y -p "$PWD/mpi-prefix" -c conda-forge openmpi=5.0.11 fftw autoconf automake libtool make pkg-config
    .venv/bin/pip install mpi4py==4.1.2 cython setuptools wheel sympy numexpr
    .venv/bin/pip install --no-build-isolation --no-deps mpsort==0.1.19 'pfft-python @ git+https://github.com/MP-Gadget/pfft-python@de77401b5817e93ec69099bb560f818ee0cf0c84' 'pmesh @ git+https://github.com/MP-Gadget/pmesh@da7b574ab930836fac2410394592d62f3f04a68d'
    .venv/bin/python fft-smoke.py

The smoke inputs are development mock1 NGC clustering objects and random catalog 0. A fit needs a frozen schema for all four cap and latitude combinations, converged windows and mock cross-covariance. Obtain distinct designated development mock IDs before expanding the ensemble. Keep the sealed set untouched until analysis choices and significance calibration are locked.

## Full-row development spectra

Run `. ./build-env.sh` then `.venv/bin/python fft-full.py mock1` or `.venv/bin/python fft-full.py observed`. The driver rechecks four SHA256s, processes cap/latitude subsets sequentially and checks counts and weight sums against the independent catalog audit. Worker peak RSS on macOS is reported in bytes and includes FITS-backed mapped pages. Worker CPU includes startup. Wall time covers checksum verification and worker startup.

All splits share a 9000 Mpc/h cube centered on the observer, a 96³ mesh, first-point local line of sight, TSC resampling and two-grid interlacing. Output contains the real parts of the even monopole and quadrupole using pypower default shot-noise subtraction on the monopole. Bin centers are mode-weighted. The highest edge 0.020 h/Mpc is below the 0.03351 h/Mpc axis Nyquist limit. Catalog normalization and shot noise are computed separately for each subset. Input weights are WEIGHT × WEIGHT_FKP. No window deconvolution or fitted cosmological parameters are implied.

Observed and mock runs write separate JSON files. The observed run verifies official v1.5 SHA256s and both cap-by-latitude object/random counts against the prior independent audits. Observed data weight sums also cross-check against the pilot catalog audit.

## Observed NGC anisotropic smooth window

From fit-dev, source `build-env.sh` and run `.venv/bin/python fft-full.py observed NGC low window`, then repeat with `high`. The original input SHA256s and the previous P0, P2, wnorm, bin means and mode counts are checked at execution. The exact newly recomputed power object is handed to CatalogSmoothWindow. The window uses every masked row of observed random index 0. Its FFT grid has 48 intervals from zero to the original mesh Nyquist. The 0/2/4 theory multipoles feed the 0/2 measured multipoles after first-order wide-angle resummation. Each subset saves its measured power reference, geometric window, convolution matrix, and JSON verification separately.

The coarse window grid, periodic box, one random realization, approximate output shell averaging and selected input k and separation ranges require convergence checks. Global, radial and angular integral constraints remain uncalibrated. Absolute block norms depend on discretization and indicate mixing presence only.

The same window command accepts SGC. After computing all four masks, run `.venv/bin/python export_windows.py`. This exports four dense, losslessly compressed NPZ operators loadable with NumPy alone and `allow_pickle=False`. Each contains per-multipole theory k axes, measurement k axes, ordered multipoles, output mode counts, metadata and all matrix coefficients. Flatten a theory array shaped like `kin` in C order, multiply by `matrix_in_by_out`, and reshape to `kout.shape`. The exporter compares both coefficients and a seeded probe-vector application against pypower and records per-archive SHA256s and sizes in windows-portable.json. Recorded window seconds exclude the prerequisite fit-reference spectrum recomputation.
