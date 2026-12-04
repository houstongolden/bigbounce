# Mean removal for a finite band of isotropic input power

A single input shell measures how one wavelength couples to the outgoing survey modes. Here we instead populate a band, 0.0008–0.0012 h/Mpc, with constant nonnegative power P₀ = 6π²/(q_hi³−q_lo³) (Mpc/h)³. The q²dq phase-space measure gives the isotropic field unit variance. Thus the table gives responses per unit incident variance. First-point monopole and quadrupole weights, output binning, grid assignment, self-pair convention and random catalog match the [fixed-q experiment](../angular-response/README.md). Every incident direction is phase-averaged before its powers enter the radial sum.

## Reproduction

From this directory, run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 python radial.py`, then `python check.py`. The calculation requires the checksum-verified little-endian selection staged by the [angular-response ingestion](../angular-response/select_rows.py) and its NumPy, SciPy and Astropy dependencies. This run reused the 143 MB local selection of 4,476,740 randoms. It streamed no catalog bytes over the network.

The reference uses four-point Gauss–Legendre radial integration and a degree-17 Lebedev angular rule. Each radial weight includes q² and the variance normalization. The controls vary the radial rule, angular rule and grid orientation; the two-point/degree-11 rule changes both orders. Stored nodal sums permit independent reconstruction of each integrated result. For a distinct-pair convention, subtract the corresponding weighted mean of the stored monopole diagonal from that monopole; the diagonal vanishes from the complete quadrupole shells.

The independent subset oracle integrates the continuous incident directions and radii analytically. For separation s the kernel is 3[q³ j₁(qs)/(qs)] from q_lo to q_hi, divided by q_hi³−q_lo³. The diagonal is unity. Weighted double-centering gives the field-level mean removal; subtracting only the doubly weighted scalar from the raw kernel gives the comparator. Direct pair contractions use continuous input separations, the particles’ local lines of sight and the same gridded output positions as the FFT. This tests one output vector per shell on the first 128 retained subset points, independently of the finite radial or angular quadratures.

[Protocol](protocol.md) · [Numerical and nodal receipts](results.json) · [All 90 integrated estimates (CSV)](response.csv)

## Results

The isotropic band preserves the positive first-shell quadrupole discrepancy. Comparator minus field-level response is **+0.00031130758** over this band, versus +0.00020351543 at its central q alone. Both quadrupole responses are negative. The band weighting therefore matters even when the sign agrees.

| First output shell | Field-level response | Comparator | Difference | Largest fractional shift across controls |
|---|---:|---:|---:|---:|
| P0 | 0.0306321073 | 0.0324041526 | +0.00177204535 | 0.129% |
| P2 | −0.00349100114 | −0.00317969356 | +0.00031130758 | 1.610% |

All 18 shell–multipole combinations passed the preregistered sign and 10% criteria. The largest fractional shift was 4.946% in shell 2 of P2. For the first-shell P2 difference, reducing radial order alone moved the estimate by +4.6421 × 10⁻⁶, reducing angular order alone by +3.8646 × 10⁻⁷, and rotating the degree-17 rule by −3.7364 × 10⁻¹². The 128-point subset pair check gave a worst absolute error of 2.52 × 10⁻¹⁴ for the reference calculation across both responses, both poles and nine representative outgoing modes. The two-point radial rule showed a worst absolute error of 4.38 × 10⁻⁷ on that subset. The full fixed-q x replay agreed with the previous calculation to 6.60 × 10⁻¹⁷.

The run used 658 antipodal orientation and radial-node combinations in 179.6 seconds, with 1.12 GB peak resident memory. These convergence checks apply to this band, spectrum, mask and fixed output mesh. Other input wavenumbers, anisotropic input power, mesh dependence and the native survey estimator require separate evidence. This finite-band geometry response does not estimate a cosmological parameter.
