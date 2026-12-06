# QSO drives the southern DESI sky–redshift response

At the prespecified southern low-latitude shell
\(k=0.007090285\,h\,\mathrm{Mpc}^{-1}\), changing QSO placement
alone produced **−18.127 ± 0.002** percentage points of the native
regional peak. Changing LRG alone produced **+0.594 ± 0.025**
points. The mixed interaction was **−0.130 ± 0.0003** points,
giving the reproduced joint response of **−17.664 ± 0.026** points.
LRG alone offset part of the decline and failed the prespecified
75% same-sign criterion. The northern high-latitude region instead
showed a predominantly LRG response.

![QSO, LRG and mixed responses in four DESI regions](tracer-attribution.png)

| Region | Shell \(k\) | QSO alone | LRG alone | Mixed interaction | Both toggles |
|---|---:|---:|---:|---:|---:|
| NGC low latitude | 0.00316 | −0.30 | +1.13 | −0.06 | +0.78 |
| NGC high latitude | 0.00709 | +0.02 | −5.00 | +0.01 | −4.97 |
| SGC low latitude | 0.00709 | −18.13 | +0.59 | −0.13 | −17.66 |
| SGC high latitude | 0.00508 | +8.32 | +0.21 | +0.003 | +8.53 |

The table uses the strongest joint shell in each region and reports
means across eight paired draws. The stated errors describe Monte
Carlo uncertainty within this mock. All values are percentage points
of the corresponding native regional peak.

The archived native-offset bilinear term at the southern low-latitude
shell was −18.437 points. The mixed-arm decomposition now resolves it
into −18.113 points from the QSO placement toggle against the
factorized LRG offset, −0.194 points from the LRG toggle against the
factorized QSO offset, and −0.130 points from the two toggles jointly.
The large native-offset term therefore mostly comes from a single-tracer
placement change interacting with an existing offset on the other side.
The result distinguishes which assignment is changed from what field
that change is projected against.

All eight target and tracer combinations used the exact archived
balanced quantiles, weights, and normalization. Both-factorized and
both-conditioned spectra reproduced all archived shell values exactly.
The largest within-target mixed finite difference versus direct Fourier
product residual was \(1.46\times10^{-14}\) of the native peak.
One rank on the Pro took 233.79 seconds and 3.06 GB maximum RSS.

The [preregistered protocol](protocol.md) defines the baseline-referenced
tracer effects. The [measurements](result.json), [reducer](reduce.py),
and [prior balanced report](previous-summary.json) reproduce the full
table. This is an estimator attribution within one public mock.
The group-redshift dependence was learned from that realization.
[DESI survey calibration](https://arxiv.org/html/2604.05213v1#S3.SS3)
uses independently generated randoms and a mock ensemble.
