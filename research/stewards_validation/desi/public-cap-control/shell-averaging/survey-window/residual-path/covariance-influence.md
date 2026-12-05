# Covariance weighting changes which DESI measurements drive the shift

The 384-vector synthetic covariance changes both the fitted latitude contrast and the apparent leverage of individual bins in released mock 1. With all nine bins, the lowest bin's local contribution flips from +4.489 under equal weighting to −0.612 under synthetic covariance weighting. Dropping that bin increases the synthetic covariance fit's local response and concentrates it in the next bin (+15.486). All entries are in fitted fNL units.

| Weighting and cut | Measured contrast, centered | Measured contrast, averaged | Local residual response | Full residual contribution |
|---|---:|---:|---:|---:|
| Equal, all nine bins | +10.285 | +19.245 | +6.847 | +5.627 |
| Synthetic joint, all nine bins | −5.115 | −1.110 | +0.363 | +0.347 |
| Equal, lowest omitted | +54.705 | +67.310 | +8.526 | +8.730 |
| Synthetic joint, lowest omitted | +13.901 | +27.096 | +16.471 | +10.428 |

The local synthetic covariance contributions from P0 and P2 are −2.461 and +2.824 with all nine bins, and +2.017 and +14.454 with the lowest omitted. The fitted-shape contribution remains in the difference between the two noiseless fits. The tangent overshoots the full residual contribution by +6.043 in the last row. A blind replay should report both quantities with its fixed empirical covariance and both predeclared cuts.

For H the full Hessian of half the weighted squared loss, J the model Jacobian and a the gradient of the high-minus-low fitted amplitude, the data gradient is C⁻¹JH⁻¹a. The code assigns rᵢ times its ith component to each original bandpower. This retains cross-latitude covariance without counting whitened channels as individual bins. Omitting a bin takes the retained principal submatrix of C before factorization, giving the marginal covariance of the retained data. The synthetic matrix probes sensitivity to plausible correlations in the software and supplies no DESI uncertainty estimate.

Run `python covariance_influence.py` in the same fit environment as the existing residual-path calculation. The covariance loader checks the frozen fixture digest and the program checks the mock spectrum and four window digests. The scaled-identity case recovers the independent per-bin results and signed derivatives are checked by refitting at ±0.001. [Protocol](covariance-protocol.md) · [Native-coordinate results](covariance-influence.json)

A separate derivative-free Powell fit evaluated measured endpoints against the explicit dense precision matrix. Its three starts recovered all four synthetic-covariance contrast endpoints to within 0.000032 in fNL. This independently checks the optimizer and whitening path with the same power model and inputs. The replay produced identical endpoint receipts. In the same environment run `python verify_covariance_endpoint.py`. [Independent optimizer output](covariance-endpoint-check.json)

[Package replay](replay-package.md) consumes a frozen native row and its four matched windows at the same covariance fit entry point. The example reproduces both cuts without relying on the estimator's in-repository data paths.
