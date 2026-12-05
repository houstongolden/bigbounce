# What the mean wave number misses in a DESI shell

Evaluating the CAMB linear local-PNG power response at the mean wave number underestimates its first-shell average by **3.57%** on the development grid and **3.32%** on a grid that reproduces the public DR1 quasar release. For a pure inverse-square response, the discrepancies are 9.53% and 8.86%. The matter power and transfer function make the physical response less steep.

![Two panels show the decline in the bin-center response error with increasing wave number and the signed recovery error for three noiseless input amplitudes.](shell-response.png)

## A known-input fit

We generated noiseless, unconvolved monopoles and quadrupoles from the exact discrete shell averages at z=1.491, using the development CAMB model and its fixed growth rate. We refit tracer bias and primordial amplitude jointly using equal weight per retained power bin. Mode-averaged theory recovers every input within 0.0000001 on both grids. On the 9000 Mpc/h development cube, single-center theory gives:

| Injected amplitude | Fit with all nine bins | Fit omitting the first bin |
|---:|---:|---:|
| −10 | −10.524 | −10.529 |
| 0 | −0.239 | −0.358 |
| +10 | +10.243 | +9.848 |

Dropping the first bin increases the absolute offset at zero input. The fit also responds to approximating the Gaussian baseline and to its tradeoff with tracer bias. These offsets belong to this deterministic unwindowed experiment. The estimated latitude contrast and its uncertainty still require the four mask-specific survey responses, integral constraints, and a matched covariance. The existing windowed pipeline evaluates theory on the input grid of each window matrix. These numbers are not a correction to its outputs.

## Checks against public and development products

The first public shell's mean wave number and 19 modes imply a candidate cube length of 10,008 Mpc/h under the isotropic-grid hypothesis. Direct integer-vector enumeration matches all 18 subsequent native pilot-shell counts and centers. Independent enumeration on the documented 9000 Mpc/h development cube matches all nine bins in each of the four observed masks and four development mock-1 masks. The first coarse shell contains 898 public-grid modes and 658 development-grid modes. Identical edges alone cannot establish equivalent averages.

For every released multipole (0, 2, 4) and every coarse shell, combining the caps before or after mode-count averaging agrees within 9.1×10⁻¹² (Mpc/h)³. Equal-weight averaging of the two fine shells changes the first combined monopole by −3,894.39 (Mpc/h)³. It is a binning difference in the same public data. It supplies no independent mock sample.

## Reproduce

Run the parent release reader to obtain the three checksum-pinned public HDF5 summaries. Run `python reproduce.py DIRECTORY` with NumPy and h5py and compare with [the geometry receipt](result.json). Run `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python physical_response.py` using the established fit environment (CAMB 2.0.5, NumPy and SciPy) and compare with [the physical-response receipt](physical.json). The geometry check reads only public observed spectra and previously committed development summaries. The physical test requires no new FFT or catalog download.

[Geometry protocol](protocol.md) · [Physical-response protocol](response-protocol.md) · [Cap-control inputs](../README.md) · [Development model](../../fit-dev/matched_response.py) · [DESI data release](https://data.desi.lbl.gov/doc/releases/dr1/vac/full-shape-bao-clustering/)

The originally proposed 10,000 Mpc/h cube fails nine of the eighteen released native-bin count checks. The inferred 10,008 Mpc/h candidate matches all eighteen mean wave numbers within 3.5×10⁻¹⁸ h/Mpc. Assigning each enumerated mode its native shell's published mean power independently reproduces the regrouping. Equal-weight fine-bin averages give RMS differences of 1,311.63 and 906.23 (Mpc/h)³ for the combined monopole and quadrupole. [Original proposed-box protocol](../../public-cap-shells/protocol.md) · [Candidate tests and bin-center differences](box-results.json)

The [four-window extension and released mock-1 fit](survey-window/README.md) carries the comparison through the actual development window matrices and refits the same measured spectrum. Its all-bin high-minus-low shift is +8.96 in fNL.
