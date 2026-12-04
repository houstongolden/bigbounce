# Full-footprint finite-wave response

The frozen protocol uses every mock1 NGC index-0 random passing the latitude and redshift cuts. From this directory, run `python run.py` with NumPy, SciPy and Astropy to stream the named FITS directly into memory. Run `python summarize.py` to inspect the saved receipt without downloading the FITS.

For each incident mark (cosine or sine), let A be its weighted Fourier field and B its weighted mean times the mask field, each divided by total weight. The subscript ℓ weights the first particle by (2ℓ+1) times the Legendre polynomial of its line of sight against the output wavevector. The exact phase-averaged response is the real part of the sum over marks of (Aℓ−Bℓ)(A0−B0)*. The comparator retains Aℓ A0*−Bℓ B0*. Rank minus exact equals the real part of the sum of Aℓ B0* + Bℓ A0* − 2 Bℓ B0* over the two marks. Both cross terms and twice the template power enter the signed discrepancy. Responses are dimensionless per unit incident variance. The summed normalizations cancel the amplitude-squared/2 of the injected real wave.

Each random retains its original position for the incident phase, its own line of sight and its catalog weight. Only the output Fourier position is assigned to the nearest grid point. Each result includes self pairs. Subtract the corresponding saved self term for a distinct-pair convention. The monopole diagonal is constant for this assignment, and the quadrupole diagonal averages to zero on the complete cubic shells. These bookkeeping terms describe deterministic random geometry. Galaxy shot noise and a stochastic sky signal are outside this test.

The two origins and resolutions measure grid sensitivity. The largest shell includes modes beyond the coarse mesh's axis Nyquist limit. The fine mesh samples every archived mode below Nyquist. A continuum response or the production interlaced catalog estimator requires further checks.

## What the full mask settles

All 1,312,214,400 archive bytes matched the pinned SHA-256. Of 11,612,435 catalog rows, 4,476,740 passed the cuts, with summed weight 3,972,418.891887888. The complete run took 1,783.76 seconds. The 896-row direct distinct-pair oracle agreed with its gridded Fourier counterpart to 1.19 × 10⁻¹⁶.

| First shell | Field-level response, 96³ | Rank-one comparator, 96³ | Comparator minus field-level | Largest shift from 96³ across four grids |
|---|---:|---:|---:|---:|
| P0 | +0.01991663 | +0.02047831 | +0.000561678 | 2.03% |
| P2 | −0.00096132 | −0.00301908 | −0.002057758 | 2.55% |

The full mask resolves the earlier subsample disagreement in the first quadrupole shell for this plane wave. Both resolutions and both grid origins give a negative discrepancy, well inside the frozen 25% tolerance. The rank-one comparator overstates the magnitude of the negative response by a factor of 3.14. At higher wavenumber, P2 discrepancies change sign in shells 4 and 9 across grids, and P0 discrepancies change sign in shells 8 and 9. These calculations establish a response of this one footprint to this one incident direction and wavenumber. They supply neither a full survey window nor an estimate of primordial non-Gaussianity.

![First-shell response and signed grid sensitivity in all nine shells.](response.svg)

[Download the long-form CSV](response.csv) for all 72 shell, multipole, mesh and origin combinations. Each row identifies the input receipt by commit and SHA-256. Run `python3 plot_response.py` to regenerate the figure and table without third-party packages. In the lower plot each shell has its own scale, so whiskers compare grid sensitivity relative to that shell’s reference discrepancy. Crossing zero indicates a change of sign across grids. The raw dimensionless magnitudes are in the CSV.
