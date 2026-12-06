# Sky–redshift dependence at fixed DESI redshift marginals

Conditioning random redshifts on the released mock's sky groups increased the
external-minus-mock response in three of four regions by nine-shell RMS.
The largest change was in the southern low-latitude region. Its mean moved
from −16.91 to −34.53 percentage points of the native regional peak at
\(k=0.00709\,h\,\mathrm{Mpc}^{-1}\). The interaction was
−17.62 ± 0.06 points across eight paired draws. Both arms targeted the
same cap-wide weighted distribution for each reference curve. This is
evidence that matching a one-dimensional weighted redshift curve is
insufficient to predict the low-k cross response of this public mock.

![Four regional external-minus-mock response curves](angular-radial.png)

| Region | Factorized response RMS | Conditioned response RMS | Largest signed interaction ± draw SE |
|---|---:|---:|---:|
| NGC low latitude | 9.51 | 9.41 | +0.77 ± 0.02 |
| NGC high latitude | 27.22 | 29.48 | −4.96 ± 0.03 |
| SGC low latitude | 15.08 | 23.56 | −17.62 ± 0.06 |
| SGC high latitude | 7.48 | 11.70 | +8.53 ± 0.01 |

Each value is in percentage points of its own region's native peak.
The SGC low peak interaction decomposes into −0.014 QSO-only, +0.787
LRG-only, and −18.392 points from the bilinear QSO–LRG term. The eight
draws quantify Monte Carlo assignment noise on one released realization.
The full Monte Carlo error includes each draw's finite weighted redshift
imbalance. Its maximum weighted cap TV distance from the fitted target
was 0.00349 across both factors, targets, tracers and caps.

The fitted tables cover 27 observed sky groups per tracer in NGC and 14
in SGC, indexed by latitude side and the sorted PHOTSYS/NTILE combination.
They preserve the regularized seed's log odds ratios. The largest verified
absolute row-mass residual was 7.12e-14. The rank-one negative control
checks that removing odds-ratio structure reproduces the cap-factorized
redshift assignment with common uniforms. It tests the assignment step.
The primary run replayed the native cross spectrum and re-hashed all
64 uniform streams against the previous factorized experiment.

The conditional table can capture both angular selection and structure
from mock1. A held-out mock comparison with a table trained on disjoint
realizations can quantify generalization. DESI's actual [radial integral
constraint calibration](https://arxiv.org/html/2604.05213v1#S3.SS3)
uses independently generated three-dimensional randoms and paired
calibration mocks. Survey inference also needs their likelihood
and covariance. Neither systematics nor \(f_\mathrm{NL}\) is estimated here.

The [preregistered protocol](protocol.md) defines the estimand. The
[paired measurements](result.json) include all regional shells and fitted
tables. The [reducer](reduce.py) uses the Python standard library.
The generator and control depend on the pinned native DESI analysis
environment. The single-rank Pro run took 149.80 seconds and reached
2.80 GB maximum RSS. No external compute was used.
