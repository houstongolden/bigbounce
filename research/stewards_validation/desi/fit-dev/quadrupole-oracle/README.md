# Independent check of the two northern low-latitude quadrupoles

Both negative mock1 quadrupoles survive an independent Cartesian mesh calculation and a direct particle-line-of-sight Fourier calculation. The two bins are coordinates 9 and 10 (zero-based) of the 72-coordinate development fit. Powers below are in (Mpc/h)³.

| k range (h/Mpc) | Signed modes | Archived pypower | Independent 96³ | Independent 144³ | Particle LOS, no survey mesh |
|---|---:|---:|---:|---:|---:|
| 0.002–0.004 | 658 | −52,019.03274 | −52,019.03369 | −52,054.04870 | −52,085.87209 |
| 0.004–0.006 | 1,850 | −37,368.23596 | −37,368.23659 | −37,393.73864 | −37,415.48908 |

The 96³ replay agrees within 0.001 power units. The finer mesh moves toward the particle result in both shells. Relative to the archived mesh, the particle calculation is more negative by 0.1285% and 0.1265%. This measures the combined effect of gridding the density, evaluating the line of sight at mesh nodes and mesh compensation. The two discretizations do not provide a general error bound. The test addresses a numerical explanation for these particular bandpowers on one mask and realization. It does not distinguish statistical fluctuation from a tracer, mask or response-model mismatch.

**Estimator.** Both paths share the original redshift, latitude, weight and comoving-coordinate selection. They hash-check the raw northern catalogs and use all 213,174 tracers and 4,476,740 randoms. Write W for the signed object weights (randoms multiplied by −α, α=0.0458815434). For continuum modes form A₀=ΣW exp(−ik·r) and A₂=ΣW L₂(k̂·r̂) exp(−ik·r). Average 5 Re(A₂* A₀)/I over both signs of every lattice mode in the same shell of the 9,000 Mpc/h cube. The native quadrupole has no explicit shot-noise subtraction. This convention retains the same-particle terms. Independently multiplying the CIC tracer and normalized random densities on the 10 Mpc/h normalization grid gave I=3.553183436513 versus the archived 3.553183436510.

**Two numerical routes.** The mesh path uses its own C++ TSC paint, a half-cell interlace, NumPy transforms, six Cartesian LOS dyads at the mesh nodes and squared TSC compensation. It does not call pypower or pmesh. The square is required because the native estimator applies both compensation factors to the scalar Fourier leg. The particle path uses FINUFFT on the signed object weights and weighted dyads with each original particle LOS. Its internal interpolation targets an ungridded Fourier sum at relative tolerance 10⁻¹⁰. Independent explicit sums at integer lattice modes (4,0,0) and (6,3,0), one per shell, agreed within 3.1×10⁻⁸ in unnormalized complex amplitude. The archived spherical-harmonic FFT and this Cartesian tensor implementation use different arithmetic. Shared upstream selection remains outside this cross-check.

**Replay.** Use the existing fit-dev Python environment with NumPy, Astropy and FINUFFT 2.4.1. Compile in scratch and run on the retained local mock1 catalogs. No finer-mesh windows or other realizations are required.

```sh
c++ -O3 -std=c++17 -shared -fPIC oracle.cpp -o "$scratch/oracle.so"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    python oracle.py "$mock1_catalog_dir" "$scratch/oracle.so"
```

[Full precision and input hashes](results.json) · [Archived spectrum](../fft-full.json) · [Native FFT convention at the installed revision](https://github.com/cosmodesi/pypower/blob/8606a05b357357c7cc71a5324cc3fdbdda522875/pypower/fft_power.py) · [Assignment and interlacing](https://github.com/cosmodesi/pypower/blob/8606a05b357357c7cc71a5324cc3fdbdda522875/pypower/mesh.py)
