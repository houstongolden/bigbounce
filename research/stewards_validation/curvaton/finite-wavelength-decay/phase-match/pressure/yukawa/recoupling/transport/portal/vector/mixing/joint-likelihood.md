# Joint likelihood for the radiation benchmarks

The joint calculation uses the ACT DR6 lite P-ACT-LB release configuration. It combines ACT TT, TE and EE, Planck low-multipole temperature and SRoll2 polarization, cut Planck plik-lite spectra, ACT plus Planck lensing with CMB-dependent corrections, and the DESI DR1 BAO measurements. The Planck high-multipole cuts are 1000 in TT and 600 in TE and EE. Both primary CMB datasets use the same temperature calibration with the ACT dipole prior. [ACT-lite release configuration](https://github.com/ACTCollaboration/DR6-ACT-lite/blob/627aeafb88ae5ad1aa66b406bea2d65cfa66a27d/yamls/p-act-lb-lcdm.yaml) · [ACT lensing likelihood](https://github.com/ACTCollaboration/act_dr6_lenslike) · [DESI DR1 cosmological analysis](https://arxiv.org/abs/2404.03002)

Each charge scenario supplies two fixed radiation densities from the thermal calculations. CLASS evolves a perfect interacting fluid and adds the photon-cooling increment to the standard ultrarelativistic free-streaming component. The local fit varies the baryon and cold-dark-matter physical densities, scalar tilt, acoustic scale, primordial amplitude, optical depth, and the two ACT calibration parameters. It fixes the helium mass fraction at 0.245 and retains the same neutrino mass and FIRAS temperature across all scenarios.

The first pass uses a shared central-difference CLASS response. The second pass evaluates a new one-sided finite-difference response around each scenario’s exact readback, with a smaller fitting interval. Optimization interpolates the tabulated low-$\ell$ polarization log likelihood between knots. The release lensing corrections are affine in the input spectra at these settings, so the local fit uses the released binned lensing prediction. Every exact spectrum checks the binned calculation against the unmodified release evaluator. All final likelihood values use fresh CLASS spectra and distances and the native low-$\ell$ table. The absolute low-$\ell$ likelihood carries a convention-dependent offset, so comparisons use differences with respect to the matched local $\Lambda$CDM fit. The BAO adapter passes all 12 distance measurements in release order and checks the release evaluator against the full-vector likelihood.

## Results

| Benchmark | $N_{\rm idr}$ | Additional free-streaming $\Delta N_{\rm ur}$ | Joint $\Delta\chi^2$ |
| --- | ---: | ---: | ---: |
| Zero extra radiation | 0.00000 | 0.00000 | +0.00 |
| Hidden fluid, zero direct charge | 0.10713 | 0.00000 | +2.58 |
| Direct charge $1.36\times10^{-10}e$ | 0.11098 | 0.00302 | +2.88 |
| Direct charge $10^{-9}e$ | 0.36603 | 0.20415 | +26.70 |

The two low-charge scenarios differ by 0.30 in joint chi-squared. The high-charge case draws most of its penalty from the ACT and cut Planck primary spectra. Its DESI BAO contribution improves slightly at the refit while its lensing contribution increases. All four exact scores improved after recentering. The largest difference between the second local approximation and its exact readback is 0.15 in absolute chi-squared, down from 2.68 on the first pass.

These are conditional comparisons at fixed helium with the benchmark’s approximate neutrino treatment. A charge limit would require a continuously varied charge, propagation through helium and neutrino thermodynamics, and a likelihood fit with exact cosmology reoptimization. The published pure self-interacting radiation limit uses a different parameterization. [ACT DR6 extended-model analysis](https://arxiv.org/html/2503.14454v2#S6.SS5.SSS1)

![Component contributions to the joint likelihood for three radiation benchmarks](joint-profile.png)

[Initial fit](joint-profile-first-pass.json) · [Recentered exact readback](joint-profile.json)

## Reproduce

1. Install the pinned CLASS Python wrapper and ACT DR6 lite revisions in [data provenance](joint-data-provenance.json), along with Cobaya 3.6.2 and `act-dr6-lenslike==1.2.1`.
2. In the chosen packages directory install the release data with `cobaya-install act_dr6_cmbonly act_dr6_cmbonly.PlanckActCut planck_2018_lowl.TT planck_2018_lowl.EE_sroll2 act_dr6_lenslike bao.desi_2024_bao_all --packages-path <packages>`.
3. Generate the acoustic-scale-matched benchmark with `act_slice.py --matched-acoustic-scale` as described in the [ACT-only check](README.md).
4. Run `python joint_profile.py --packages <packages> --slice <acoustic-scale-receipt> --output joint-profile-first-pass.json`.
5. Repeat with `--refine-from joint-profile-first-pass.json --output joint-profile.json`, then run `python plot_joint_profile.py joint-profile.json joint-profile.png`.

The data-provenance tree hashes are the SHA-256 of concatenated file hashes and paths relative to the Cobaya data root, in lexical order. Each row uses the customary two spaces before the filename and a final newline. All computation ran on the MacBook Pro CPU.

## Independent methods review

A targeted Claude Code review on the Pro used the signed-in first-party OAuth harness and reported model `claude-opus-5-5`. It reviewed the public method without access to the fitted numbers. Its highest-priority checks were to reoptimize using exact CLASS spectra, vary helium with a BBN consistency calculation, and test whether nonlinear matter prescriptions change the lensing readback. It also flagged the massive-neutrino temperature approximation after photon cooling. The implemented likelihood uses each scenario's CMB spectra for the lensing correction and its CLASS drag scale for BAO. A full neutrino distribution and light-element abundance calculation remains necessary for a particle-physics claim.

The [coupled primordial-abundance calculation](bbn/README.md) checks how helium and neutrino heating change these benchmark penalties.
