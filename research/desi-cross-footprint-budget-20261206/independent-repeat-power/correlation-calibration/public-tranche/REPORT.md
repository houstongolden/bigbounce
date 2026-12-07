# Forty repeat banks calibrate DESI's public South benchmark

On the Pro, 40 fresh paired paint banks on public EZmock 1 SGC high latitude
gave a shell 9 paired correlation of **0.84008** and a challenger-to-reference
standard deviation ratio of **0.89394**. The allocations are 48/24 and 32/32
on the same frozen painter. The paired intervals below describe repeat variation
on this one fixed mock.

![Paired correlation and standard deviation ratio by radial shell](south-repeat-calibration.png)

| Shell 9 endpoint | Estimate | 95% paired bootstrap interval | Leave-one-bank-out range |
| --- | ---: | ---: | ---: |
| Prefix correlation | 0.84008 | 0.74004 to 0.90911 | 0.81177 to 0.85398 |
| Challenger/reference SD ratio | 0.89394 | 0.75988 to 1.05981 | 0.86637 to 0.92445 |

The paired correlation interval includes the prior South planning value
of 0.8272. The SD ratio interval spans the prior 1.05 ceiling. The normal-model
Fisher interval was 0.71592 to 0.91273.
Bank 2026121229 accounted for
13.14% of
absolute centered correlation influence. Against the 1.05 SD-ratio reference,
the Gaussian correlation statistic was
1.83636 and the studentized
covariance statistic was 1.84405.
These statistics are descriptive diagnostics under the frozen protocol.

The 40 serial bank times sum to **1.371 hours**. The median bank
took 123.04 seconds. The painting loops sum to 1.139 hours.
The maximum normalized closure residual was
1.14e-14. The frozen reducer matched
byte for byte on replay. The separate validator verified raw and receipt
digests, all nine shells, the paired resamples, and the shell 9 covariance
statistics. The run used one local MPI rank and no paid compute.

The prior 32/32 stop decision governs the operational reference. Bootstrap
coverage and transfer to independent mocks remain open. The Air reserve
stayed sealed for this tranche. The [frozen protocol](PROTOCOL.md) specifies
the 65,536 PCG64 paired resamples and the [replay instructions](REPLAY.md)
describe the historical lineage inputs. Extracting the paired bank archive
beside the reduction gives the standalone cross-check its expected input
paths.

[Full result](public-tranche-reduction.json) · [Bank receipts and raw data](public-tranche-banks.tar.gz) ·
[Independent validator](crosscheck-final-tranche.py) ·
[Verification output](independent-verification.txt) · [Figure code](plot-calibration.py)
