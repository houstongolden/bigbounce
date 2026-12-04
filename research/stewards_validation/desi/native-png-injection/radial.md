# Radial velocity injection on the mock1 SGC footprint

For each of the eight earlier Gaussian matter fields, we use the same Fourier modes to compute the comoving linear peculiar displacement u = v/(aH). With the inverse Fourier sign exp(+ik·x), the continuity equation gives u(k) = i f k δm(k)/k², so −∇·u = f δm. Here f = fσ₈/σ₈ from the common CAMB solution at z = 1.491. All positions and displacements use Mpc/h. The zero mode vanishes. We interpolate each Cartesian component from the original 96³ band-limited field at the source positions, project onto each object's own radial unit vector n, and move the tracer to s = x + n (n·u). Randoms stay at x. All signed tracer weights are evaluated at x. This is a number-conserving radial displacement and includes higher-order advection from the finite mapping. It is a single-time velocity realization. It does not evolve the velocity over the light cone, add virial motions or recalibrate the input tracer bias.

**Footprint convention.** The released radial selection, FKP and completeness weights and redshift cuts select and weight sources before they move. The selection edges therefore move with the tracer; randoms keep the original edges. The response includes the radial Jacobian and advection of the selection. A survey-selected-after-displacement mock would need sources from outside those cuts and a selection model in observed redshift. The first-point estimator uses the actual varying line of sight. Its window convolves a leading plane-parallel prediction; it does not exactly reproduce all these geometric and boundary terms.

**Independent expectation.** Linearizing about a fixed line of sight gives δs = (b+fμ²)δm + fNL bφ Φ. The odd half-difference at ±A has input multipoles 2 A bφ (Pm/M) times (b+f/3, 2f/3, 0) for ℓ = (0, 2, 4). The previously calibrated full-random mask maps these into the two measured multipoles. The paired velocity-only comparison subtracts the saved real-space response seed by seed. The wrong-phase test holds the matter velocity fixed and replaces only the PNG potential. All fits project onto each multipole separately, using equal weights across the nine bins. The resulting projections share phases and do not form independent constraints. [DESI model and window conventions](https://arxiv.org/abs/2411.17623)

**Reproduce.** Run the [original command](README.md#reproduction) with `--radial` to produce [the 40 spectra](radial.json), then with `--radial --convergence` to produce [the five 128³ estimator spectra](radial-128.json). The fine-mesh run repeats only the first seed and leaves the input field and interpolation unchanged. Run `python check_radial.py` to recompute the [paired results](radial-check.json).

## Results

For the paired ±100 inputs, the native monopole gives **91.02 ± 9.53**. At fixed normalization the monopole and quadrupole projections give **90.75 ± 9.66** and **276.82 ± 150.99**. The quadrupole alone resolves the total amplitude poorly. The corresponding wrong-phase projections are **−19.00 ± 11.11** and **−74.19 ± 93.84**. The one-sided monopole shifts are +140.26 ± 14.49 and −41.24 ± 13.45 under the linear template.

Subtracting the velocity-free measurement seed by seed exposes the incremental velocity effect. On a template expecting 100 for each multipole it gives **76.84 ± 6.17** (monopole) and **122.00 ± 10.70** (quadrupole). Both signs agree; the monopole falls 23% below the predicted increment. The table shows the scale dependence. Errors are Gaussian-phase Monte Carlo standard errors at one fixed mask and catalog split. These differences do not uniquely identify the source of the offset. Finite-box/window approximation, local geometry, selection advection and the integral constraint all differ from the comparison template.

| k (h/Mpc) | Velocity-only P₀ ± SE | Theory P₀ | Velocity-only P₂ ± SE | Theory P₂ |
|---:|---:|---:|---:|---:|
| 0.00316 | 1,266 ± 197 | 2,285 | 2,268 ± 260 | 1,713 |
| 0.00508 | 1,455 ± 138 | 1,766 | 2,399 ± 322 | 1,874 |
| 0.00709 | 1,312 ± 133 | 1,318 | 2,224 ± 403 | 1,693 |
| 0.00908 | 989 ± 76 | 1,018 | 1,670 ± 223 | 1,453 |
| 0.01106 | 770 ± 51 | 815 | 1,334 ± 137 | 1,230 |
| 0.01305 | 633 ± 24 | 667 | 1,108 ± 112 | 1,038 |
| 0.01505 | 547 ± 19 | 555 | 969 ± 83 | 879 |
| 0.01704 | 456 ± 11 | 467 | 786 ± 65 | 746 |
| 0.01903 | 378 ± 15 | 392 | 633 ± 30 | 631 |

At f = 0.93235 the radial displacement RMS spans 1.24–1.32 Mpc/h. For the first seed, 266 of 502,988 tracers move outside the initial redshift cuts; they remain in this before-displacement-selected sample. An independent real-space centered-difference check on k ≤ 0.003 h/Mpc gives a 0.594% relative L² residual in ∇·u + fδ. Raising only the estimator mesh from 96³ to 128³ changes the signed response by 0.00152% in P₀ and 0.0892% in P₂ (vector L² relative to the first seed's 96³ spectrum). This constrains estimator-mesh sensitivity for one field; field-mesh, volume and selection convergence remain open. The 96³ and 128³ runs took 140.4 and 20.5 seconds respectively.

[Separate the measured velocity increment into fixed-footprint and transport terms.](transport.md)
