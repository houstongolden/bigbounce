# Curvaton acoustic transfer is curved across the sampled band

The outgoing radiation acoustic norm falls monotonically at the 17 sampled wave numbers. Relative to a power law fixed by the two previously measured endpoints, its largest interior excess is **28.43% in amplitude** at dimensionless q=0.00948683. The same assumed initial amplitude would give a **64.96% excess in squared envelope** there. This compares two transfer descriptions for the specified history and mode normalization. The acoustic norm is not a predicted sky spectrum.

![Curvaton acoustic norm and relative error of the endpoint power law](acoustic-band.png)

At the highlighted point, moving the coherent-to-averaged handoff from oscillation 200 to 100 changed the norm by 0.00572%. Tightening the solver changed it by 0.000550%. With the tighter solver, extending the readout from H/Γ=0.02 to 0.01 changed the norm by 0.0000139%. The largest one-period norm drift across the original grid was below 10⁻⁵. Instantaneous radiation density still depends on acoustic phase.

A secondary removal control held the initial modes, background, metric terms and decay prescription fixed while setting the averaged pressure term to zero after handoff. For the low, highlighted and high wave numbers, the pressureless envelope reproduced the amplitude curvature: its logarithmic departure from its own endpoint fit differed by only 1.21×10⁻⁶ at the highlighted point. The pressure term therefore does not account for the broad amplitude curvature in this comparison. This retest leaves the role of the inherited mode and earlier evolution open. The parent closure is motivated by the free oscillating-field result, with an explicit extension to slow decay. [Free-field pressure derivation](https://arxiv.org/abs/0902.4738) · [Parent coupled calculation](../README.md)

The Pro reproduced the full 17-point sweep and convergence-control JSON byte for byte. First-party Claude Code OAuth (claude-opus-5-5) independently recommended checking handoff, solver and readout stability before treating an envelope residual as a property of the transfer. The late-readout control was frozen before the sweep output was read. The pressure removal comparison was added after seeing the primary result. [Protocol](protocol.md) · [Measured sweep](results.json) · [Control calculations](controls.json)

Run `python measure.py` and then `python controls.py` in the parent fit environment, with `figure.py` in the plotting environment.
