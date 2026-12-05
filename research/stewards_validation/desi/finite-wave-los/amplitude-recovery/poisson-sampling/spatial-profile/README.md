# A matched total and radial noise profile leave a directional residual

In DESI development mock1, the native quasar catalogue and the globally rescaled synthetic support assign almost identical fractions of squared weight to three broad redshift shells. After subtracting the same mask mean, their predicted independent-count noise differs across directions. The strongest high-latitude combination in the frozen 12-dimensional space has 13.0% more native variance than the support predicts. The table reports variance ratios, not amplitude ratios.

| Northern cap region | Native / support, individual features | Native / support, all linear combinations | Shell total variation | Support matrix condition number |
|---|---:|---:|---:|---:|
| Low latitude | 0.974–1.058 | 0.944–1.102 | 0.183% | 21.0 |
| High latitude | 0.977–1.026 | 0.963–1.130 | 0.034% | 16.0 |

The largest native-minus-support shell-share difference is 0.183 percentage points for low latitude and 0.034 for high latitude. The features are sine and cosine plane waves along the three Cartesian axes, at 0.001 and 0.006 h/Mpc. They include one scale below the published pilot fit's first band. For each object, subtract the support's first-weighted feature mean. The normalized sum of the resulting outer products weighted by the squared object weights estimates the shape of the data-only Poisson noise matrix. The extrema are generalized eigenvalues and bound every variance ratio in this particular feature space.

One 232,058,880-byte public quasar FITS stream matched its archived SHA-256. The catalogue counts and first two native weight sums matched the original northern-cap measurements in both regions. The two support files passed their frozen hashes. This is a plug-in measurement on one development realization. It leaves the actual multipole bandpower covariance, the cross-half estimator variance, and the held-out cosmological contrast open.

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python profile_noise.py` with NumPy, SciPy, Astropy and the two existing geometry files. [Frozen protocol](protocol.md) · [All matrices, eigenvalues and shell fractions](results.json) · [Source catalogue index](https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1/)

## Where the discrepancy survives

The most discrepant high-latitude direction selected on one half of the quasar rows gave **12.7% and 12.9% more variance** on the opposite half when the two roles were reversed. Low-latitude excesses were 9.9% and 10.4%. Across 16 disjoint choices of the synthetic support rows, each support differed from the other 15 pooled by at most 1.43% on this feature space. Substituting the complete selection catalogue kept the maximum high-latitude ratio at 1.131. These checks distinguish selection of noisy extrema and the arbitrary support offset from the remaining catalogue discrepancy. They share the same realization and leave its cause open. [Disjoint-row check](split-protocol.md) · [Support perturbation and Claude review](support-check.md)

The effect of fitting a survey mean on the shot-noise term is established in the integral-constraint literature. The contribution here is the numerical comparison on the public northern mock1 catalogue, with fixed features, public matrices and two reproducible controls. [de Mattia and Ruhlmann-Kleider](https://arxiv.org/abs/1904.08851)

## Fitted scales and independent reproduction

![Native-minus-support fractional differences in the mean monopole shot term and independent-half cross-monopole variance across nine fitted bins.](fitted-shot-noise.png)


Restricting the archived matrices to sine and cosine at 0.006 h/Mpc alone yields variance ratios of 0.986–1.014 at low latitude and 0.990–1.016 at high latitude. At 0.001 h/Mpc alone, below the pilot fit range, the maxima are 1.101 and 1.100. Mixing features of the two scales produces the larger directional extrema above. On the full 98,292 signed mode vectors and nine fitted shells, the native versus support **mean auto-shot** monopole differs by at most 0.2151%; the largest quadrupole difference is 0.2486% of the raw monopole shot level. [Fitted-shell calculation, oracle and all bins](bandpower-protocol.md)

For a clean replay, run the checked-in [low-mask selector](../../../angular-response/select_rows.py) and [high-mask selector](../../../radial-latitude/select_high.py) before the scripts in this directory. They each stream and hash the same 1,312,214,400-byte public random FITS, producing two binary geometry files totaling 371,597,920 bytes. The profile and disjoint-row scripts independently stream and hash the 232,058,880-byte public tracer FITS. The deterministic support-offset check uses only the two geometry files and the primary JSON.

For the independent-half **cross monopole at zero signal**, the native shot-only variance is 3.0–3.9% lower than the support model at low latitude and 4.2–4.9% lower at high latitude across all nine fitted bins. The direction reverses relative to the largest directional excess. This calculation predicts the variance of a different, shell-averaged quantity; it does not establish how much the fitted cosmological parameter shifts. [Exact cross-variance calculation and independent checks](cross-variance-protocol.md)
