# Curvaton acoustic transfer is curved across the sampled band

The outgoing radiation acoustic norm falls monotonically at the 17 sampled wave numbers. Relative to a power law fixed by the two previously measured endpoints, its largest interior excess is **28.43% in amplitude** at dimensionless q=0.00948683. The same assumed initial amplitude would give a **64.96% excess in squared envelope** there. This compares two transfer descriptions for the specified history and mode normalization. The acoustic norm is not a predicted sky spectrum.

![Curvaton acoustic norm and relative error of the endpoint power law](acoustic-band.png)

At the highlighted point, moving the coherent-to-averaged handoff from oscillation 200 to 100 changed the norm by 0.00572%. Tightening the solver changed it by 0.000550%. With the tighter solver, extending the readout from H/Γ=0.02 to 0.01 changed the norm by 0.0000139%. The largest one-period norm drift across the original grid was below 10⁻⁵. Instantaneous radiation density still depends on acoustic phase.

A secondary removal control held the initial modes, background, metric terms and decay prescription fixed while setting the averaged pressure term to zero after handoff. For the low, highlighted and high wave numbers, the pressureless envelope reproduced the amplitude curvature: its logarithmic departure from its own endpoint fit differed by only 1.21×10⁻⁶ at the highlighted point. The pressure term therefore does not account for the broad amplitude curvature in this comparison. This retest leaves the role of the inherited mode and earlier evolution open. The parent closure is motivated by the free oscillating-field result, with an explicit extension to slow decay. [Free-field pressure derivation](https://arxiv.org/abs/0902.4738) · [Parent coupled calculation](../README.md)

The Pro reproduced the full 17-point sweep and convergence-control JSON byte for byte. First-party Claude Code OAuth (claude-opus-5-5) independently recommended checking handoff, solver and readout stability before treating an envelope residual as a property of the transfer. The late-readout control was frozen before the sweep output was read. The pressure removal comparison was added after seeing the primary result. [Protocol](protocol.md) · [Measured sweep](results.json) · [Control calculations](controls.json)

Run `python measure.py` and then `python controls.py` in the parent fit environment, with `figure.py` in the plotting environment.

## Where the curvature enters

A three-wave-number intervention used the same endpoints and the already selected interior location q = 0.00948683298. Each trace was compared with the power law through its own endpoints. The full interior offset was 0.108683 dex.

| Intervention or residual | Interior offset after intervention (dex) | Contribution to the full offset (dex) |
|---|---:|---:|
| Fix the inherited norm | 0.087395 | 0.021288 |
| Also fix the inherited direction | 0.067173 | 0.020222 |
| Also fix the mass-ramp output | 0.030803 | 0.036370 |
| Subsequent evolution with the fixed input | 0.030803 | 0.030803 |

The inherited state accounts for 0.041510 dex when its two terms are combined. Explicit finite-wavelength evolution through the mass ramp accounts for 0.036370 dex. The remaining 0.030803 dex survives when wave number varies only after that ramp. Fixing the earlier stages raises the amplitudes at both the interior and high endpoints. The high endpoint rises more, so the chord rises toward the interior amplitude.

The three full amplitudes reproduced the original archived numbers. Rotating the full interior state by a common complex phase changed the outgoing norm by 1.12 × 10⁻¹⁰ relatively. The increments sum to the full residual by construction. This conditional decomposition uses one anchor and intervention order. It localizes the curvature along the chosen solution without resolving mixed effects, deriving a covariant mass-generating interaction or computing a cosmological observable.

Run `python band/decompose.py` with NumPy and SciPy from the `pressure` directory. [Frozen protocol](decompose-protocol.md) · [Numerical results](decompose.json)

An independent numerical check rebuilt the ramp's two-by-two propagator with midpoint matrix exponentials and Richardson extrapolation. The map agreed with the adaptive solver to relative matrix error below 5.8 × 10⁻¹² at all three wave numbers. Its determinant also matched the integrated friction identity within 5.3 × 10⁻¹³ relatively. These checks test the implemented background and ramp equation. [Independent solver](ramp-check.py) · [Matrix and determinant results](ramp-check.json)
