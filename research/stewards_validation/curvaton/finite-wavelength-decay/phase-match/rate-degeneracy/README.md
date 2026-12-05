# Does matching superhorizon conversion preserve the acoustic envelope?

For the dust-contraction benchmark, fix the same bounce scale, initial radiation temperature, curvaton energy at H=m and complex incoming unit plateau mode. Run `python compare.py > results.json` with SciPy and NumPy. The dust density inherits (s δs+v δv)/(3C), where C=(s²+v²)/6, v is proper velocity in mass units, and dust momentum inherits Uc=v δs/(3C) at H=m. On the initial zero-potential slice with fixed radiation density, choose radiation momentum to satisfy the Einstein constraints. Dust inserted at H=m has no controlled oscillation averaging there: this initial stress/momentum projection defines the comparator. Setting both velocities equal while preserving the constraints measures one alternative.

Use the existing complex radiation norm at H/Γ=0.02, E²=|δr/4−Φ|²+|kUr/(√3 aH)|²; each model is radiation dominated here. Fix present angular k with a single thermal bath and subsequent entropy conservation. At fixed initial temperature and tB, aB(today=1) scales as entropy growth to power −1/3, hence q_d/q_res=(S_d/S_res)^(1/3). Frequency denotes the equivalent free-wave frequency labeling k, not an observed radiation signal.

| model | superhorizon derivative | entropy growth | E at fixed q=.0003 | E at same physical k (7.730 kHz) |
|---|---:|---:|---:|---:|
| resolved field | 26.95917 | 4.69273 | 0.216459 | 0.216459 |
| dust, fitted Γ | 26.95917 | 4.69744 | 0.091139 | 0.091110 |
| dust, same Γ | 20.33887 | 2.47179 | 0.214518 | 0.264186 |

At fitted Γ/Γ_res=0.1662998812 the physical-k envelope is 42.09% of the resolved value, despite agreement of the zero mode. The equal-velocity projection gives 42.089%. The dust envelope changes by less than 4×10⁻⁷ fractionally under tolerance refinement and drifts below 10⁻⁶ over its final sampled period for the fitted physical-k case. The common-rate control retains the same physical bounce scale; its long-wave scalar amplitude therefore differs. The result distinguishes the two fixed histories in this ideal radiation transfer. Survival to a present observable requires radiation transport, thermalization and damping.

![Superhorizon slopes and outgoing acoustic envelopes for the three decay models](transfer-comparison.png)

**Supplementary figure.** A, the fitted dust rate reproduces the resolved long-wave curvature slope to the digits shown. B, the same fit retains 42.09% of the outgoing radiation envelope at the lower band edge, after matching each model's entropy ruler. The same-rate dust control isolates the effect of rate fitting at fixed physical wavelength. Both panels use a unit perturbation of the initial plateau field in reduced Planck units. Bars show deterministic transfer coefficients, with no statistical error bars. Switching the resolved handoff from oscillation 100 to 200 changes its lower-edge envelope by 0.0000134%; changing the fitted dust initial momentum prescription changes its envelope by 0.004%. These checks leave thermal transport and the systematic accuracy of the pressure closure open.

**Clean-input replay.** Export the committed curvaton subtree with `git archive d4be2334 research/stewards_validation/curvaton`, extract it into an empty directory, and execute `OPENBLAS_NUM_THREADS=1 python compare.py > replay.json` from this subdirectory. The independent replay took 6.14 s wall time and matched results.json byte-for-byte (SHA-256 `43c6e1fd8c92f664d4f676156c2fb240ff2dd758d6f5cbcbafd3c00c3917ee6b`). This replay recomputes dust transfer and reads the archived resolved transfer. Run `python figure.py` with Matplotlib to regenerate the figure.
