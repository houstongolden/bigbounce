# Squeezed local-PNG response of a threshold tracer

This test injects a known coupling between a long primordial potential and independent short density amplitudes, then counts threshold crossings. It targets the tracer-abundance step that the earlier linear power template assumed. The mask comes from the checksum-verified mock1 NGC random0 catalog, with the existing low-latitude selection, weights and grid assignment. No catalog quasar positions or held-out samples enter this calculation.

The local convention is Φ = φ + fNL(φ² − ⟨φ²⟩), with φ = 3ℛ/5 in matter domination. Splitting φ into long and short parts gives the squeezed cross term 2 fNL φL φS. Taking the long mode as constant across each short region gives a short linear-density multiplier 1 + 2 fNL φL. The long Gaussian field uses the finite-box power (9/25)(2π²/k³) As (hk/kpivot)^(ns−1), with k in h/Mpc and kpivot in 1/Mpc. Input parameters match the adjacent CLASS comparison. All box modes above 0.003 h/Mpc and the zero mode are removed. The short variables represent independent unresolved regions within each populated cell. This scale-separation model omits short self-coupling, short spatial correlations, dynamics and redshift evolution. [Local ansatz](https://arxiv.org/abs/astro-ph/0606001) · [Halo response](https://arxiv.org/abs/0710.4560)

Each region hosts a tracer when its rescaled standard-normal density exceeds ν = 1.5. Its Gaussian occupation is Q(ν), the normal upper-tail probability. Differentiating Q(ν/(1+2fNL φL)) at zero gives the fractional abundance response bφ = 2ν exp(−ν²/2)/(√(2π) Q(ν)). That analytic coefficient normalizes a regression of measured cell counts against the injected potential, with fixed random weights and a fitted intercept. The synthetic counts are discrete threshold crossings; the injection never sets counts from the regression model. Each positive/negative injection shares the zero-injection phases and short draws. An independent long field tests phase dependence; a zero-injection regression measures accidental correlations. Uncertainties are standard errors across 512 independent synthetic field/count realizations at fixed mask. They exclude survey and tracer-model uncertainty.

## Measured amplitudes

| Field or control | Recovered amplitude ± Monte Carlo SE |
|---|---:|
| +100, subtract matched Gaussian baseline | +100.089 ± 0.196 |
| −100, subtract matched Gaussian baseline | −100.060 ± 0.193 |
| Half the positive-minus-negative difference | +100.074 ± 0.130 |
| Gaussian baseline alone | +1.785 ± 1.253 |
| Paired difference against unrelated long phases | +0.229 ± 1.643 |

The fixed mask contains 4,476,740 random objects in 1,105 populated cells. For a single realization, the paired odd response has standard deviation 2.950.

## Reproduction

Run `python recover.py /path/to/QSO_ffa_NGC_0_clustering.ran.fits` with NumPy and Astropy. [Machine-readable results](results.json) include the full catalog hash, seed, box, number of long modes, single-realization scatter and regression means.

The released randoms supply the selection geometry only. This experiment estimates a controlled tracer response conditional on access to the input potential. A native DESI quasar monopole/quadrupole fit would additionally require a correlated tracer density, velocity field, independently calibrated quasar bφ, stochastic occupation and the production selection/estimator pipeline. These numbers cannot calibrate a quasar fNL likelihood or establish sign recovery in survey data.
