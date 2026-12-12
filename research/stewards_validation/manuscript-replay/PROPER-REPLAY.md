# Amplification table in proper time

The [proper-time program](proper_replay.py) reproduced all 12 displayed gains on page 6 of the [review draft](direction.pdf). The [full output](proper-replay.txt) gives all 84 comparisons against the [field-clock table](finite-control.txt), covering seven frequency ratios and three directions. Maximum relative discrepancy against the rounded data was 6.09 × 10⁻⁹. Changing the perturbation solver tolerance by a factor of 100 changed the gains by at most 7.28 × 10⁻¹⁰ relative.

## What changed

Start at the central bounce, solve the uncombined field and scale equations with Radau to the two g = 1 events, and evolve the mean expansion and shear integrals directly. The conserved shear momentum fixes s. The proper-time endpoints are approximately −0.318727 and 0.881412 in model units. For each wave use the [metric expansion](ADM-CHECK.md) and solve a dense five-variable system at every evaluation. Evolve local momenta with explicit volume dilution using LSODA. This avoids the original field clock, background solver, projected action implementation and analytic inverse.

For the energy readout, use the untransformed gradient matrix on (x, kχ), equivalent to the transformed matrix on (x, kχ − δx). The triangular congruence cancels the coordinate change. The state uses local momentum divided by a constant, so the transfer matrix preserves the canonical form after multiplying the final form by the final-to-initial volume ratio. The worst infinity-norm residual was 5.67 × 10⁻¹¹.

Run `python -B proper_replay.py` here with NumPy, SciPy and SymPy and assertions enabled. Columns mu6, mu5 and mu4 refer to μ of 10⁻⁶, 10⁻⁵ and 10⁻⁴ respectively. The solver uses the central seed and the same action and endpoint definitions. This is an internal numerical cross-check. The tolerance comparison is not an interval error bound. The largest gain still depends on the definition of unit initial amplitude and does not predict an observed spectrum.
