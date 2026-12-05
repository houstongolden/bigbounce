# Kinetic transport through curvaton decay

The shared ideal-to-kinetic switch is at H/Γ_ref = 100, when the condensate contains 28.59% of the total energy. Only 4.87 × 10⁻⁵ of the eventual increase in comoving radiation energy has occurred at this point. Starting at H/Γ_ref = 300 reduces that fraction to 5.54 × 10⁻⁶. These fractions are computed from a⁴(ρ_visible+ρ_hidden) minus its common initial value and include no bath-to-bath transfer because the exchange cancels in the sum. The switch therefore moves the hierarchy before nearly all modeled curvaton radiation production. The field and radiation before that switch still follow the ideal matching prescription. [Protocol](active-protocol.md) · [Late-only comparison and equations](kinetic.md)

Both complex components use the same initial state for the ideal and dissipative runs. Internal hidden relaxation preserves its monopole and dipole, the two baths exchange equal and opposite energy and momentum, and the actual hidden quadrupole feeds the shear force and metric slip. The visible viscosity η/s = 0.1 is a diagnostic input. The hidden rate uses the same shear-matched relaxation prescription as the earlier late-only calculation. No collision integral or earlier perturbative damping was inferred from the fit.

At the middle wave number, moving hidden transport from the post-decay interval to the earlier switch lowers the final total norm by a further 7.84%. Including visible shear gives a 9.14% decrease when compared with the matching late-only closure. The final amplitude at that wave number changes by −0.041% when the switch is moved from H/Γ_ref = 100 back to 300, and by +0.094% when it is moved forward to 30. Seeding the hidden quadrupole with its local stationary estimate at the primary switch changes the final norm by less than 1.3 × 10⁻⁷ relative. The exact numbers are conditional on these transport prescriptions.

| q | Total norm vs ideal, hidden relaxation | Total norm vs ideal, also visible viscosity |
|---:|---:|---:|
| 0.000300 | −1.56% | −1.57% |
| 0.00948683 | −24.85% | −26.76% |
| 0.030000 | −25.19% | −42.19% |

The three-point excess above the power law through the endpoints is 28.43% in the ideal model, 20.46% with hidden relaxation, and 42.43% with the visible-viscosity benchmark added. At the upper endpoint the visible benchmark with the earlier start reduces the norm by 20.21% relative to its late-only counterpart. The larger interior excess under this benchmark comes from preferential attenuation of the upper endpoint. The relative excess survives these cases, with a substantially transport-dependent size.

The ideal continuation reproduces its late-start comparison to better than 6.5 × 10⁻⁶ relatively across all sampled outputs. The upper mode's amplitude changes by −0.348% when the switch moves back to H/Γ_ref = 300 and by +0.00230% under hierarchy enlargement and tighter integration. The maximum normalized Einstein-constraint residual across the active-phase calculations is below 2.3 × 10⁻⁹. The low-mode run reproduced byte for byte.

This is a test of three samples, one background, one shear-matched hidden relaxation model and one visible viscosity benchmark. It does not settle the microscopic transport coefficients or identify an observable signature. Any comparison to measurements must also evolve the physical pivot and species through the subsequent thermal history.

To reproduce, run `python transport/active.py --index I` for I = 0, 1 and 2 and save the outputs as `0.json`, `1.json` and `2.json` in a single directory. Run `python transport/active.py --assemble DIRECTORY` to generate the receipt. The plotted lines connect the three evaluated samples. [Numerical receipt](active-results.json) · [Active-decay comparison](active-kinetic-response.png)
