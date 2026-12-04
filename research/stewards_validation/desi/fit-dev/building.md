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
