# Which cap sets the combined DR1 quasar spectrum?

The northern Galactic cap contributes **67.0225%** of the DESI DR1 combined quasar spectrum in this release. The southern cap contributes **32.9775%**. Using the two published FKP normalizations reproduces all **1,569** published powers (523 bins each for ℓ = 0, 2, 4), with maximum absolute difference **1.46 × 10⁻¹¹ (Mpc/h)³**. The three spectra are measurements of the same sky sample with different footprints. GCcomb supplies an algebraic control, not an independent realization.

Within 0.002 ≤ k ≤ 0.020 h/Mpc, equal cap weighting instead shifts the monopole by up to **5,459.85 (Mpc/h)³** and the quadrupole by up to **3,352.39 (Mpc/h)³** across the 18 native shells. These are differences between combination rules; no covariance or significance was estimated. This check uses the released 0.001 h/Mpc shells directly. It does not equate them to the nine wider development shells or infer a high-minus-low latitude spectrum from whole-cap powers.

## Inputs and calculation

Use the three observed v1.0 QSO 0.8–2.1 HDF5 spectra in the release's **data/spectrum/** directory, with no angular pair cut, rotation, or RIC/AMR correction. These are distinct from the fiducial corrected likelihood. All files match the DESI release SHA-256 list. The script reads the stored power directly without an additional shot subtraction. It checks common k, bin edges and mode counts, additivity of the normalizations and shot numerators, and the per-bin reconstruction with northern weight norm_N/(norm_N+norm_S). The reported monopole shot numerators divided by normalization are 45,542.53, 51,105.20 and 47,376.96 (Mpc/h)³ for NGC, SGC and GCcomb; the stored higher-pole shot numerators vanish.

With Python, NumPy and h5py installed, run `python reproduce.py /path/to/local/staging --fetch > replay.json` and compare with [the result](result.json). Downloads comprise three 111,684-byte observed summaries and a 12,236-byte release checksum list. No individual mock outcomes are inputs. The calculation tests a published data-product identity and the numerical consequence of equal weighting. Validating a fitted primordial amplitude or a latitude contrast needs its own matched windows, sample and covariance.

[DESI product definitions](https://data.desi.lbl.gov/doc/releases/dr1/vac/full-shape-bao-clustering/#dataspectrum) · [Official observed spectra and checksums](https://data.desi.lbl.gov/public/dr1/vac/dr1/full-shape-bao-clustering/v1.0/data/spectrum/) · [Independent reader](reproduce.py)
