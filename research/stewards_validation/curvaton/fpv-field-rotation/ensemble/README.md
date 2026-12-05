# Summing two canonically normalized modes preserves the discrepancy

For the printed mixed coefficient, the same finite-time isotropic Gaussian state gives different **total field variance** when the two identical free fields are represented in bases differing by 45°. At K=1 the rotated prediction is 29.42% higher. The alternative −18 coefficient restores covariance along the entire registered interval. This extends the [single-displacement test](../README.md) by populating both oscillator modes and both field and momentum quadratures.

| K = k tB/aB | Aligned total | Rotated total, printed −9 | Relative change | Rotated longitudinal / entropy variance |
|---:|---:|---:|---:|---:|
| 0.1 | 0.53714043 | 1.25779902 | +134.166% | 0.01404424 / 1.24375478 |
| 1 | 0.08045463 | 0.10412105 | +29.4159% | 0.02971631 / 0.07440474 |
| 3 | 0.01689382 | 0.01689392 | +0.000605% | 0.00829783 / 0.00859609 |

Each entry is per normalized real Fourier oscillator in the units of the [protocol](protocol.md), with ℏ=1. Both −18 traces equal the aligned column to roundoff. For a fixed k, any common Fourier-volume or dimensionless-power factor cancels in the reported ratio. The trace tests coordinate independence. The projected powers use the same physical momentum direction and its orthogonal entropy direction in both coordinate systems.

**State and transfer.** For x=asinh(t/tB), P=a³ Q̇=C Qₓ with C=aB³/tB. At x=−1 the two independent mode columns satisfy U=I/√(2Cω), V=−i√(Cω/2)I, ω=K cosh(1)^(2/3). Thus the symmetric field covariance is I/(2Cω), the momentum covariance is CωI/2 and the symmetric cross-covariance vanishes. We rotate the field and momentum indices of both complex columns together, propagate to x=+1, then express the covariance back in the original physical axes. No state is rediagonalized in the new basis. This finite-time preparation is specified even when the printed rotated instantaneous mass has a negative eigenvalue.

The reduced equation is Qₓₓ+[K² cosh(x)^(4/3)I+L]Q=0. In the aligned basis L=0. At 45° the printed matrix has longitudinal and entropy eigenvalues +1/2 and −1/2, so opposite frequency shifts need not cancel in the quadratic sum. The −18 control gives L=0 in both bases. The full cosmic-time calculation independently assembles the momentum-dependent effective mass with FPV's inverse-momentum prescription and evolves Q,Q̇. Both methods test the same prescribed free background. [FPV effective equations, Eqs. 24–30](https://arxiv.org/html/2509.06148v1#S3)

**Numerical controls.** Over 65 sampled times the full and reduced transfers agreed within 1.14×10⁻¹⁰ on the protocol scale. The maximum symplectic residual was 9.63×10⁻¹¹ and the canonical two-column Wronskian residual was 2.14×10⁻¹². The −18 physical phase-space covariances agreed within 3.74×10⁻¹⁶. Symplecticity holds within each printed basis even when its two predictions disagree. Checks, eigenvalues and unrounded outputs are in the [receipt](results.json).

This is a finite-interval symmetry check of the adopted propagation equations on two free fields. The finite-time choice does not establish a cosmological vacuum, a matching condition, or a curvature spectrum for the published interacting trajectory. Reproduce with `python ensemble.py` (NumPy and SciPy).
