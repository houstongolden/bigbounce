# Observed development modes

Run `sh fetch.sh` then `../pilot/.venv/bin/python measure.py` from this directory after obtaining the observed v1.5 QSO data files in ../pilot. The runner verifies all four observed release digests against the public DESI checksum file. Only random catalog index zero is used.

For each latitude sample and redshift interval, compute the weighted mean exp(+ik·x) over observed objects minus that over the corresponding randoms. Both caps are pooled, with WEIGHT × WEIGHT_FKP, ICRS Cartesian axes and comoving distances (Mpc/h) in flat Ωm=0.315 ΛCDM. Low/high correspond to |b|≤40° and >40°. Redshift lower and upper cuts are strict. The shift is broad (0.8–3.1) minus narrow (0.8–2.1), a complex vector taking account of amplitude and phase. Reported RMS averages squared complex shifts across the three axes. results.json stores all real/imaginary parts. Different redshift ranges change the radial footprint, weights, normalization, and tracer population. No independent skies, significance, fNL measurement, or calibrated covariance follow from this diagnostic.

| k (h/Mpc) | Low-latitude RMS shift | High-latitude RMS shift |
|---:|---:|---:|
| 0.002 | 0.001437 | 0.000988 |
| 0.005 | 0.001524 | 0.000539 |
| 0.010 | 0.001459 | 0.000691 |
