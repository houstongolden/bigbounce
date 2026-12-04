# Matched DR1 and development mock power spectra

The same CPU estimator measured all retained rows in four masks, for both observed DR1 v1.5 quasars and development mock 1. Each mask has nine common Fourier bins from 0.002 to 0.020 h/Mpc. The estimator used the same line-of-sight convention, multipoles (0 and 2), mesh, physical box and mask definition. The random catalog, normalization and shot-noise term are specific to each input and mask.

| Sample | Objects | Randoms (index 0) | Wall time with input checks | Peak process RSS |
|---|---:|---:|---:|---:|
| Observed DR1 | 856,831 | 12,690,698 | 41.0 s | 13.27 GiB |
| EZmock 1 | 856,978 | 18,126,285 | 45.8 s | 12.94 GiB |

[Observed spectra](fft-observed.json) and [mock spectra](fft-full.json) include bin centers, mode counts, normalization, shot noise and input hashes. These are windowed development spectra. An anisotropic window matrix, integral-constraint treatment and independent paired null covariance are needed for a calibrated latitude contrast in fNL.

## Reproduce

First run the catalog checks in [the main pilot](../README.md) and [the observed-mode pilot](../observed-modes/README.md). Build the environment in this directory with Python 3.12:

```sh
python3.12 -m venv .venv
.venv/bin/pip install numpy==2.5.5 scipy==1.18.1 astropy==8.0.3
.venv/bin/pip install --no-deps 'pypower @ https://github.com/cosmodesi/pypower/archive/8606a05b357357c7cc71a5324cc3fdbdda522875.tar.gz'
```

Follow [the isolated Apple Silicon MPI build](building.md) for the full FFT estimator. From this directory run:

```sh
. ./build-env.sh
.venv/bin/python fft-full.py mock1
.venv/bin/python fft-full.py observed
```

For the independent smooth-window software check, run `.venv/bin/python check_window.py`. It measures weighted random-pair counts in 40 separation bins with a seeded 4,000-object sample from each mask, then produces four finite 560 × 4 monopole-only matrices. The short-separation normalization and finite random density limit this to a software check. Its [outputs](window-smoke.json) should not be used as the final survey response.

## Four anisotropic development windows

For each observed cap and latitude subset we recomputed the reference spectrum, matched its normalization, used its own random catalog mask, and built the geometric window with first-point wide-angle mixing. Each operator maps 3,219 input elements (theory multipoles 0, 2, 4) to 18 outputs (9 bins for each of 0 and 2). All six multipole blocks were nonzero. The four window calculations took 34.36 seconds in total after computing the reference spectra. A seeded vector applied to each portable operator reproduced the native pypower output exactly.

[Checksums and round-trip results](windows-portable.json) · [Window construction and open integral-constraint tests](window-protocol.md) · [Rerun commands](building.md)

The single random index and the chosen mesh and transform grid are development settings. Check random density and resolution, calibrate the effect of estimating the survey selection function, and estimate covariance from independent paired realizations before a parameter fit.

[Measured mock fits, six matched and parent-cap matrices, and a catalog-weight injection](matched-mock.md) test which estimator choices move the latitude contrast. The one-realization fits have no covariance-calibrated significance.
