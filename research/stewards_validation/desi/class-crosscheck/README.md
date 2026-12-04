# Independent CLASS check of the primordial density transfer

CLASS 3.4.4 and CAMB 2.0.5 agree to **0.01761% at z=1.491** and **0.02219% today** across ten selected wavenumbers between 0.0001 and 0.195 h/Mpc. The largest discrepancy at each redshift occurs at 0.1 h/Mpc. At the first measured DESI bin center, 0.00315959 h/Mpc, CLASS differs from CAMB by +0.000571% at z=1.491. The input was the published fit cosmology. No catalog data, realized spectra or likelihood entered this check. [Numeric rows](results.json)

### What was compared

Both codes evolve adiabatic linear perturbations in a flat ΛCDM universe with h=0.6736, ω_b=0.02237, ω_c=0.1206441345126498, T_CMB=2.7255 K, Y_He=0.24565603936, A_s=2.083×10⁻⁹ and n_s=0.9649 about 0.05 Mpc⁻¹. Use synchronous CDM gauge and the density of baryons, CDM and the massive neutrino weighted by their background energies. CLASS uses `matter_source_in_current_gauge=yes` to avoid the default velocity correction, and reads total matter `pk.dat` and native `d_m`. CLASS `d_tot` also includes radiation and would be a different variable. CAMB uses its default total linear matter power from the existing fit setup. [CLASS parameters](cosmology.ini) · [CAMB transfer variables](https://camb.readthedocs.io/en/latest/transfer_variables.html)

The transfer is positive M=√(P_m/P_Φ). For numerical k in h/Mpc, P_Φ=(9/25)(2π²/k³) A_s(hk/0.05)^(n_s−1) in (Mpc/h)³. CLASS independently produces P_m through its own Boltzmann evolution. As a check against a common convention mistake in the power-ratio calculation, compare with −5d_m/3 on the native CLASS grids. The minus converts the CLASS density transfer convention to the CAMB density sign (CLASS documents the relative −k² factor in the native transfer header), and 5/3 converts curvature to the primordial potential. This second route bypasses both P_m/P_Φ and late-time growth normalizations. The worst native-grid fractional difference is 1.03×10⁻⁸ at z=1.491. The original CAMB normalization used a separate native-transfer check. [DESI equations 2–3 and 7](https://arxiv.org/html/2411.17623v2#S2.E3) · [Fit-method check](../fit-dev/matched-mock.md)

### Residual differences and numerical controls

We matched total massive-neutrino density ω_ν=0.0006448993754, one species, and split N_eff=3.044 into 2.02933333 massless and 1.01466667 massive in the relativistic limit. Set T_ncdm/T_γ=(4/11)^(1/3)(3.044/3)^(1/4), with one unit of degeneracy. CLASS inferred 0.05999995 eV. The codes use different phase-space quadratures and approximations as massive neutrinos become nonrelativistic. Both use RECFAST-family recombination and tanh reionization at z=10. CAMB uses its fitted RECFAST parameters, including hydrogen fudge 1.125 and helium fudge 0.84724, while CLASS retains its released RecfastCLASS defaults. We retained these solver differences; no recombination coefficient was fitted to force agreement. As background diagnostics CAMB and CLASS return ages of 13.77941 and 13.77970 Gyr, and drag redshifts 1059.9784 and 1059.9287, respectively. These checks do not isolate a unique cause of the remaining power differences.

CLASS outputs are interpolated in log k/log P with monotone cubic interpolation. The standard run uses 80 samples per decade; the refined run uses 160, perturbation sampling step 0.05 and integration tolerance 10⁻⁷. Ten actual CAMB queries span the long-wave, measured and higher-k window-input scales at both redshifts. The maximum standard/refined CLASS transfer difference was 0.00276%. The prespecified relative solver agreement target was 0.5%. This comparison tests transfer amplitude on the sampled k range. It supplies no end-to-end estimator calibration, negative-bias sign injection or independent mock covariance.

### Reproduce

The source is the official [CLASS v3.4.4 release tag](https://github.com/lesgourg/class_public/tree/3ad9caf3f9425cc7d6e17298e82c5b7b61f7bee3). Its codeload archive had SHA-256 `479be8294ec55618084b6aaa1a1c483ec2feef6d3e0b5cc249562787ab6e39f3`. The build used Apple clang 17.0.0 (clang-1700.6.4.2), arm64 Darwin, default pthread support, and one make job. Source, archive, binary and output together used 38 MiB. The local CAMB environment already contained NumPy and SciPy.

```sh
commit=3ad9caf3f9425cc7d6e17298e82c5b7b61f7bee3
mkdir -p ~/Code/science-stewards/class-crosscheck
cd ~/Code/science-stewards/class-crosscheck
curl -fLsS "https://codeload.github.com/lesgourg/class_public/tar.gz/$commit" -o class.tgz
echo "479be8294ec55618084b6aaa1a1c483ec2feef6d3e0b5cc249562787ab6e39f3  class.tgz" | shasum -a 256 -c -
tar -xzf class.tgz
(cd "class_public-$commit" && make -j1 class CC=clang CXX=clang++ OPTFLAG=-O2)
# Run from this research directory, using Python with CAMB 2.0.5.
# compare.py finds the original CAMB setup in research/desi_png_reproduction.
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python /path/to/class-crosscheck/compare.py \
  "$PWD/class_public-$commit/class" "$PWD/output"
```
