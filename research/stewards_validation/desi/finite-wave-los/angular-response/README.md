# Direction-integrated response to mean removal

At one incident wavenumber, an isotropic spectrum excites waves from every direction. Here every direction sees the same mock1 NGC-low random catalog and the same local first-point line of sight. We average powers after estimating and removing each wave’s weighted mean. The comparator subtracts the power of the fitted mean from the raw response. Both are dimensionless responses per unit incident variance. Differences below are comparator minus field-level response. The output monopole and quadrupole refer to the orientation of the outgoing wave relative to the local line of sight.

## Numerical method

The positive-weight Lebedev rules integrate polynomials in the unit vector components exactly through degree 7, 11 or 17. The phase response is not a polynomial. We therefore measure the change at higher degree and under a rigid rotation of the degree-11 and degree-17 rules. Opposite input directions have identical phase-averaged power. The original three-rule test requires 50 distinct antipodal evaluations. Adding the two degree-17 rules raises the count to 146 distinct orientations. Each direction uses the sine and cosine of the true particle position; only the output Fourier phases use nearest-grid-point positions. The 96³ mesh has the original 9000 Mpc/h box, and all 98,292 signed output vectors lie below its axis Nyquist frequency. We retain self pairs; the JSON reports separate monopole diagonal terms that can be subtracted. Cubic-shell symmetry cancels the quadrupole diagonal.

For an independent check on 896 archived points, the exact angular integral of the two-point phase kernel is j₀(q|rᵢ−rⱼ|). If K is this kernel and w sums to one, the projected kernel is Kᵢⱼ−(Kw)ᵢ−(Kw)ⱼ+wᵀKw. The comparator kernel is Kᵢⱼ−wᵀKw. Contract both with explicit output pairs, including the first particle’s Legendre weight, at one signed output vector per shell. This avoids both the angular quadrature and the full simulation’s fast Fourier transform.

## Reproduction

Run `python select_rows.py` with NumPy and Astropy, then `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 python angular.py` with SciPy supporting `scipy.integrate.lebedev_rule`. Run `python tabulate.py` for the CSV. The first step hashes the entire official FITS in one forward pass and stages only four little-endian float64 values per selected row. Later runs can reuse this checksum-verified 143 MB selection. Each orientation is reduced to shell statistics before allocating the next set of fields. No raw FITS or selected rows enter Git.

The sample standard deviation over directions would mix actual direction dependence with integration error. We instead report the weighted population RMS across directions as a description of anisotropy and the absolute spread between quadrature rules as a separate convergence diagnostic. Neither is a survey error bar. One incident q supplies an angular integral only; a survey window also requires radial integration and a validated output estimator.

## Results

The direction average reverses the sign of the **first-shell quadrupole discrepancy**. At q = 0.001 h/Mpc, the earlier equatorial x wave gave comparator minus field-level response of −0.00205776. Integrating over incoming directions gives **+0.00020351543**, with a weighted directional RMS of 0.00259013. Both angular-averaged quadrupole responses remain negative. The sign reversal applies to their difference.

| First outgoing shell, 0.002 ≤ k < 0.004 h/Mpc | Field-level response | Comparator | Difference | Largest shift across degree 11/17 and rotations |
|---|---:|---:|---:|---:|
| P0 | 0.0308797912 | 0.0325682971 | +0.0016885059 | 0.00472% |
| P2 | −0.0034719254 | −0.0032684100 | +0.0002035154 | 0.08806% |

The first registered 7/11 convergence check passes 16 of 18 shell-multipole combinations and misses shell 2 for both multipoles. The additional 11/17 check passes all 18. Its largest shifts are in shell 2, 1.59% for P0 and 1.14% for P2. The reference degree-17 quadrupole difference in shell 1 changes by 8.23 × 10⁻¹³ upon rotation. The subset pair oracle bounds the largest tested absolute discrepancy between degree-17 quadrature and analytic j₀ contraction at 7.46 × 10⁻¹⁰ across either rotation, either response, both multipoles, and nine selected vectors. The full-catalog x-direction replay agrees with the archived result within 6.60 × 10⁻¹⁷ over all shells.

The catalog selection uses one checksum-verified stream of 1,312,214,400 bytes. The 146-orientation pass takes about 36 seconds with approximately 1.1 GB peak resident memory on the development host. For independent readback, load `directions.npz` with NumPy and `allow_pickle=False`. The response array axes are orientation, statistic (field-level, comparator), pole (P0, P2), and shell. The five rows of the weight array have names in `rules` and each sums to one. The file contains directional statistics without catalog positions.

[All shell estimates (CSV)](response.csv) · [Numerical receipt](results.json) · [Input identity](selection.json) · [Frozen protocol](protocol.md)
