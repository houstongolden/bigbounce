# Two uninterrupted histories, two different early states

The [restart experiment](RESTART.md) starts with one reference history and constructs alternatives at a cut. To test each alternative without an intervention we reconstructed its earlier data and integrated straight through the cut. In this reduced system both signs are accessible **if the early data can vary**. The construction gives no mechanism for preparing those data in a cosmology.

## An early quantity distinguishing the alternatives

At field −0.16, let A₄ be the order-four cosine-four coefficient of the transverse orbit area divided by its background value. In the fixed proper phase and generator normalization, A₄ = 2 W₄ + Z². The two early states have the same lower-order secondary mode Z ≈ −3.35666 × 10⁻⁶. The unaltered reference has Z = 0. Each alternative reproduces the incoming curvature harmonic and its derivative at the cut through the retained orders. The instantaneous cubic ratio is 2.084395 in both cases.

| Alternative | Early A₄ | Instantaneous derivative of Q at zero squared amplitude |
| --- | --- | --- |
| Area and kinetic ratio | 6.96149031 × 10⁻⁷ | −0.0281380 |
| Midpoint | 6.97886830 × 10⁻⁷ | +0.0435910 |
| Area and expansion | 6.99624629 × 10⁻⁷ | +0.1153200 |

Define a line from the kinetic alternative to the expansion alternative by interpolating all retained early state components. At fixed lower orders the additional equations are affine in the order-four scalar and order-five tensor variables. Their readout and the first derivative of Q are affine too. Thus the predicted zero lies at fraction 0.19614112 along this line, or A₄ ≈ 6.96830739 × 10⁻⁷. This relation holds on the specified line only. The area harmonic alone cannot predict the derivative for arbitrary data.

## Reproduction

Run `python quintic.py . pullback` in the [pinned checkout environment](QUINTIC.md#replay) or follow the [offline instructions](REFEREE.md). The [calculation](early_paths.py) integrates the 20 retained coordinates backward with DOP853 and forward with Radau, then swaps the solvers. It samples the cut without changing the forward state. It also propagates the interpolated early state at the predicted zero directly to the exit. Both implementations use the same equations and background. See the [numerical record](early_paths.txt).

## Why the original splice fails a continuity test

With the same identification of the transverse symmetry generators and proper phase, the second-order cosine-two coefficient of area is 2Z. Clearing that scalar at the cut changes this coefficient by −7.15431 × 10⁻⁶ in either alternative. The area follows from the transverse part of the induced metric. A continuous induced metric under this identification would require equal area coefficients. Adjusting a higher order cannot restore equality order by order. The coefficient is multiplied by ε² in the physical series.

Consequently the literal reset fails this necessary test for a continuous splice. The uninterrupted histories avoid a jump by changing their early data. This limited test neither solves general junction conditions nor rules out preparation over a finite interval. It does not establish finite-amplitude validity.
