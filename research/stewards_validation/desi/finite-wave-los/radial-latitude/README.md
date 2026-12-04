# Complementary northern DESI random footprints

Both sides use one development mock1 NGC index-0 random catalog. The low cut is |b| ≤ 40° and the high cut is |b| > 40°, both with 0.8 < z < 2.1 and WEIGHT × WEIGHT_FKP. High minus low below means the high comparator-minus-field discrepancy minus the low comparator-minus-field discrepancy. All responses use the same unit incident variance. Neither the deterministic quadrature controls nor the two footprints form a statistical covariance ensemble.

The isotropic input has constant P(q) on [0.0008, 0.0012] h/Mpc, normalized with q²dq/(2π²). The x control is the same band of waves incident along the equatorial x-axis, or a single wave at q=0.001 h/Mpc, as labeled. The field-level estimator fits and removes the weighted mean separately for each input phase. The comparator subtracts the separately computed power of that mean. All calculations retain self pairs, use actual particle positions for input phases and lines of sight, and project the outgoing Fourier positions onto the same unshifted 96³ NGP mesh. All nine outgoing shells and the two output poles match the [low-footprint study](../radial-response/README.md).

## Reproduction

Run `python select_high.py` once. It checks the full FITS digest and both archived split counts and weight sums while retaining only the high positions and weights. Use the existing verified low selection from [angular-response](../angular-response/README.md). Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 python compare.py`, then `python check.py`. The compact selections are local inputs excluded from Git.

The reference uses four radial Gauss–Legendre nodes and a degree-17 angular Lebedev rule. The [frozen protocol](protocol.md) specifies two radial orders, two angular degrees and a rotation. Its 10% sign-and-spread criterion applies to the two footprints separately and to their paired difference. The independent subset oracle integrates the continuous white-band two-point kernel analytically on 128 high-latitude points and contracts explicit pairs at one output vector in each shell. It includes the same diagonal as the FFT estimator. The low oracle remains in its pinned receipt.

[All 90 paired shell estimates](paired.csv) · [Full results and high nodal means](results.json) · [Verified archive partition](selection.json)

## Results

**Averaging over incident directions reverses the first-shell quadrupole discrepancy at low latitude only.** At high latitude the discrepancy is positive on the equatorial x-axis and remains positive after averaging. This holds for the single q and for the finite band.

| First shell, P2 comparator minus field-level response | Low latitude | High latitude |
|---|---:|---:|
| Single q, equatorial x | −0.002057758 | +0.002080303 |
| Single q, isotropic | +0.000203515 | +0.000414310 |
| Finite band, equatorial x | −0.002091520 | +0.002126067 |
| Finite band, isotropic | +0.000311308 | +0.000440497 |

The isotropic finite-band high-minus-low discrepancy is **+0.00012918934** in P2 and **−0.00143372156** in P0. All 18 shell–pole combinations passed the frozen criteria for each footprint and for their paired differences. The largest fractional shifts were 4.946% at low latitude, 0.097% at high latitude and 3.758% for the paired difference. None of these percentages are statistical errors. The exact finite-band kernel subset oracle agreed with the high reference to 3.10 × 10⁻¹³ in absolute response.

The single checksum-verified stream partitioned all 11,612,435 randoms into 4,476,740 low and 7,135,695 high. It took 1,606 s, followed by 266 s for the paired analysis with 1.97 GB peak resident memory. The comparison applies to these two deterministic NGC selections on the fixed output mesh, with one development random catalog and one assumed incident spectrum. It supplies no sky measurement, significance or matched-realization inference.

![First-shell signed quadrupole differences for equatorial x and isotropic input, in each latitude cut and at fixed q and across the band.](latitude-response.svg)

[Eight plotted values (CSV)](first-shell.csv) · [Reproduce the figure](plot.py)
