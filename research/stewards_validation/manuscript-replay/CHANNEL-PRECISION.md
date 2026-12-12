# How much information must the seventh harmonic carry?

The [joint harmonic comparison](FIFTH-CHANNEL.md) used equal weights. Giving harmonic seven one tenth of the weight of harmonic five lowers the best relative residual from 14.96% to 3.14% at the reference shear and fixed direction. Allowing a second adjustable scalar datum lowers it further to 1.93%. These are distances between time histories in a chosen norm. There is no assumed instrument, noise distribution or detection significance.

![With free tensor data the residual rises as harmonic seven gains weight. Allowing a scalar coordinate in addition to momentum gives a closer fit.](channel-precision.png)

## What is being compared

Use the same central window, two normalized curvature and slope pairs, 128 quadrature nodes, eight backgrounds and two direction choices as the prior calculation. Multiply both seventh-channel components by w before taking the norm. Thus w = 0 ignores that channel and w = 0.1 gives its squared residual a factor of 0.01. The mode-four target has exactly zero raw seventh-channel contribution at this order. Its norm is independent of w.

Each rival has a fourth-order mode-six scalar momentum. Adding this mode already broadens the original harmonic hierarchy. In the first two columns both free tensor pairs can adjust. The second column also allows a mode-six scalar coordinate. In the last two columns that coordinate stays zero. The third column fixes both incoming curvature and scaled slope pairs to the target values by solving for the four tensor coefficients at every trial momentum. The last column fixes those four tensor coefficients at zero instead. These are different boundary conditions, so neither of the last two columns must dominate the other.

| Weight w | Momentum | Momentum and coordinate | Match incoming pairs | Zero tensor differences |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0.000621% | 0.000120% | 0.61% | 30.15% |
| 0.01 | 0.32% | 0.32% | 2.31% | 30.44% |
| 0.10 | 3.14% | 1.93% | 21.92% | 48.89% |
| 0.30 | 8.35% | 2.51% | 59.02% | 81.83% |
| 1 | 14.96% | 3.97% | 109.84% | 97.75% |

Values use reference shear and fixed direction. A residual above 100% is possible because the exact incoming constraints can exclude the zero prediction. The two-scalar fit can require very large coefficients. No perturbative validity or physical preference for these preparations is assumed.

## An analytic check

Consider the first column only. Independently project out the two free tensor columns in each channel. Let y be the remaining fifth-channel target and a and b the remaining fifth- and seventh-channel responses per unit rival momentum. Let N be the original target norm before projection. The squared distance at trial momentum p is

    (‖y − p a‖² + w² p² ‖b‖²) / N².

For nonzero a, set α = (a · y)/‖a‖², k = ‖b‖/‖a‖, f = ‖y − αa‖/N and s = ‖αa‖/N. Completing the square gives

    p*(w) = α / (1 + w² k²)
    d(w)² = f² + s² w² k² / (1 + w² k²).

This isolates the cost of suppressing the rival's additional seventh channel. The runner compares the formula with direct least squares on the full weighted columns. It checks raw target support, tensor-column separation, target norm and the rank of the incoming constraint block before fitting.

## A bounded-error interpretation

Give the fixed target and the entire competing family the same additive error radius rN in the weighted norm. The two closed neighborhoods are disjoint exactly when d(w) > 2r. The triangle inequality proves sufficiency. At equality the midpoint of the target and its closest fit belongs to both. At w = 0 this argument applies in the retained fifth channel. If only one side has an error allowance, the boundary is d(w) = r.

For f < 2r < √(f²+s²) and k > 0, disjointness requires

    w > √[(4r² − f²) / (f² + s² − 4r²)] / k.

For an illustrative 1% radius on each side, the critical weight ranges from 0.06115 to 0.06397 across the eight fixed-direction backgrounds. For 5% it ranges from 0.37394 to 0.39487. At reference shear the boundaries are approximately 0.0630 and 0.3876. They apply only to the single adjustable scalar momentum with free tensor pairs. With two adjustable scalar data at equal weights, a 5% radius already gives overlap at reference shear. The ratio of weights alone does not specify absolute noise or a measurement protocol.

## Reproduce

Use the [extracted kit](SEVENTH.md) and run in this directory.

    python -B phase_family.py early-run/bigbounce-review early-run precision > early-run/channel-precision.txt
    cmp early-run/channel-precision.txt channel-precision.txt
    python -B check_channel_precision.py
    python -B plot_channel_precision.py

[Fit and analytic check](channel_precision.py) · [Regression checks](check_channel_precision.py) · [Figure](plot_channel_precision.py) · [Data](channel-precision.txt). Each of 256 rows lists method, shear factor, direction, weight, the four residual fractions in table order, f, s, k, α, fitted momentum, one-scalar condition number and two-scalar fit coefficient norm. The checks include previous fifth-only and equal-weight results, both solvers, monotonicity and inverse thresholds. Shared equations and inputs limit independence.
