# Covariance changes can switch the fitted minimum in DESI mock 1

Two preregistered positive-tail examples contain separate interior minima. On each path we held all 72 released bandpowers and the power model fixed and varied only the weight matrix through C(t) = (1−t) C_population + t C_sample.

![Two synthetic covariance paths where continued local minima cross](covariance-crossings.png)

| Training stream | Sample-covariance fraction at equal χ² | Contrast from population branch | Contrast from sample branch | Equal χ² |
|---:|---:|---:|---:|---:|
| 94 | 0.887222 | +9.274 | +69.077 | 91.0693 |
| 44 | 0.968689 | +2.806 | +105.241 | 87.0483 |

Each pair has positive local Hessian curvature and agrees in χ² within 10⁻¹¹. A separate derivative-free Powell calculation using the dense precision agreed on both minima at each crossing to within 0.000012 in the contrast. The objective gap in the lower panels subtracts the fit continued from the sample covariance from the fit continued from the population covariance. The population branch is already positive before each switch. Smooth motion therefore accounts for the sign transition along these paths, and switching minima accounts for the jump to the extreme positive values. The three other previously audited streams showed no resolved crossing and a maximum adjacent change no larger than 1.142.

The demonstrated crossings concern minima reached by continuation and nine starts on two selected synthetic covariance paths. They do not certify globality or prevalence. Report competing optima and objective gaps during blinded calibration, including on the covariance-trained data likelihood. Neither the switch probabilities nor the inferred latitude dependence in the sky follow from this example. The [DESI DR1 analysis](https://doi.org/10.1088/1475-7516/2025/06/029) uses a separate published analysis.

Pro Codex reproduced the JSON byte for byte. First-party Claude Code OAuth (claude-opus-5-5), given the protocol before seeing the results, independently checked what the interior curvature, objective ordering and multistart evidence can support. Run `python trace.py` in the established fit environment with one OpenMP and BLAS thread, and `python figure.py` in the figure environment. [Frozen protocol](protocol.md) · [Full continuation and refits](results.json)
