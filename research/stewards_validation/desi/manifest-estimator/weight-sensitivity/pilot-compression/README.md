# Does a 96-draw pilot improve a 384-draw covariance budget?

The pilot missed its prespecified improvement criterion. Its contrast RMSE was 16.48 versus 17.66 using all 384 draws for the full covariance. The paired RMSE difference was −1.18, with a 95% bootstrap interval of −7.81 to +5.77. Its 95th-percentile absolute error more than doubled, even though fewer fits reversed sign.

| Procedure | RMSE | Mean error (95% MC interval) | Central 95% of contrasts | 95th percentile absolute error | Opposite sign |
|---|---:|---:|---:|---:|---:|
| Full 384 | 17.66 | +2.17 (−0.12, +4.79) | −18.15 to +68.62 | 17.77 | 71/192 |
| Pilot 96, training 288 | 16.48 | −0.68 (−2.94, +1.76) | −21.01 to +52.61 | 41.27 | 46/192 |
| Same pilot, exact reduced covariance for diagnosis | 17.50 | +0.08 (−2.30, +2.62) | −18.50 to +55.62 | 52.23 | 40/192 |

Errors refer to the full synthetic population contrast of −2.388 on the fixed released mock 1. Even exact covariance inside the estimated subspace leaves substantial pilot-to-pilot scatter. Conditional means and intervals describe repeated synthetic training with this one target held fixed. They do not estimate sky uncertainty.

The preregistered pilot uniformly halves off-diagonal covariances. The compressor accepts only the ten affine model columns and pilot draws. Each frozen matrix had rank ten. The subsequent 288 training vectors occupied disjoint rows. All 192 paired trials completed nine-start fits, and all full estimates reproduced the archived baseline to within 0.003. Run evaluate.py with fit-dev Python and one OpenMP and BLAS thread.

[Protocol committed before evaluation](https://github.com/houstongolden/bigbounce/blob/3555ec945f0a41fcfc6511afa97d8e41888d8440/research/stewards_validation/desi/manifest-estimator/weight-sensitivity/pilot-compression/protocol.md) · [All paired contrasts and intervals](results.json) · [Evaluator](evaluate.py)
