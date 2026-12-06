# DESI directional averaging replay

Read the [scientific result](result.md), [registered protocol](protocol.md),
and [independent review receipt](reviewer-receipt.md). The outputs include
both meshes and a signed comparison at the output bin where each
96³ representative differs most from its shell average.

![Single-direction and shell-average responses in the DESI test](desi-shell-averages.png)

## Reproduce

The reference environment matches the prior estimator exhibit. Use Python
3.12.12, NumPy 2.5.5, SciPy 1.18.1, Astropy 8.0.3, mpi4py 4.1.2,
pypower 1.0.0 and pmesh 0.1.58 built at
`da7b574ab930836fac2410394592d62f3f04a68d`. Use one MPI rank and a
working local MPI runtime. [Prior estimator reproduction notes](https://github.com/Hubify-Projects/bigbounce/blob/c1d29bbd83c5ebaadc745c6681c660efa90d5c0f/research/desi_tagged_mesh_20261205/los-before-interlacing/results.md#reproduction)

Use the pinned [BigBounce precision and lattice helpers](https://github.com/Hubify-Projects/bigbounce/tree/41bdfdf0755ba359a3f391bfb1fe63324160edbe),
the [frozen estimator exhibit](https://github.com/Hubify-Projects/bigbounce/tree/c1d29bbd83c5ebaadc745c6681c660efa90d5c0f/research/desi_tagged_mesh_20261205/los-before-interlacing),
and the [stewards validation checkout](https://github.com/houstongolden/bigbounce/tree/8f3321b5681581c2b9605762b5b3e25485d751a7).
The [intake guide](https://github.com/houstongolden/bigbounce/tree/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/cross-tracer-intake)
identifies the four QSO and four LRG development mock-1 FITS files.
Place the two versioned sidecars alongside the verified FITS files.

```bash
intake="$STEWARDS_CHECKOUT/research/stewards_validation/desi/cross-tracer-intake"
cp "$intake/mock1-lrg-official.json" "$intake/lrg-qso-native-results.json" "$VERIFIED_MOCK1"
bash replay.sh "$BIGBOUNCE_CHECKOUT" "$ESTIMATOR_EXHIBIT" "$STEWARDS_CHECKOUT" "$VERIFIED_MOCK1" "$NEW_OUTPUT_DIR" "$PYTHON"
```

The runner checks the SHA-256 of the pinned dependencies and sidecars
before computing the two grids. It refuses to replace existing outputs.
The output verifier compares all three channels and nine bins at both
input radii to a 10⁻¹⁰ peak-relative tolerance and reports exact JSON
identity separately. Numerical agreement is the cross-platform
criterion. The original figure uses the 96³ record and Matplotlib.

No observational fit, held-out roster, catalogue payload, account
material, or production action is part of this packet.

The package replay on the Pro reproduced both archived JSON files byte
for byte in 242.05 seconds, including both input checks and the output
verifier. [Replay verification](replay-verification.json)

[Lean direction certificate](lean-certificate/README.md) checks the exact
integer-lattice lists used by both grids and includes the independently
verified exports.

[Fixed-wavelength spherical-rule check](spherical-angle-check/README.md)
compares the discrete lattice result with two angular quadrature orders
and a rotated grid.

[Direct spatial-pair estimate](direct-spatial-pair-check/README.md)
checks the exact spherical kernel at one input radius across all nine
output bins and includes the common-draw Monte Carlo covariance.
