# Can the sign change without targeting a later event?

**Yes, for some incoming waves in the reduced equations.** Choose the scalar and tensor data at field −0.16, evolve once to the exit and compare against the same reference wave. At phase 2.3 radians, switching the fourth-order prescription from kinetic to expansion changes the absolute gap derivative from positive to negative under either second-order prescription. At phase zero all four derivatives are positive. The sign contrast needs neither a splice nor initial data obtained by integrating back from the cut.

**Important limitation.** The angular fractions below assume zero fourth-order data at harmonic two. [Releasing this pair](FREE.md) can remove the sign contrast while preserving the stated matching conditions. The difference of slopes survives a shared adjustment.

This is a separate test of the [cubic draft](cubic-review.pdf). We move the matching conditions to the early slice. We no longer require the alternatives to agree with the reference at the later cut. The earlier [uninterrupted histories](EARLY.md) solve that different problem.

![The fourth-order choice gives opposite signs over 11.4 or 13.7 percent of a half-turn. Changing both gives 18.1 percent.](forward.png)

Each comparison measures the change with squared amplitude in the absolute distance to the reference at the instantaneous exit. The first two rows keep the same second-order condition and vary only order four. The last compares kinetic at both orders with expansion at both. Percentages are fitted angular lengths divided by π. No measure on the physical initial states is assumed. Dots are direct evaluations, including targeted checks in the predicted intervals.

## What is being prepared

Use the draft's fixed background, phase convention and energy circle. The reference sets all higher-order initial coordinates and momenta to zero in the retained canonical variables. For each alternative keep the same linear wave. Fix the mode-two area coefficient at second order and mode-four area coefficient at fourth order to zero. In the code these are 2Z and 2W₄ + Z².

1. Choose the initial second-mode momentum to zero either the second harmonic of the kinetic ratio or that of the normal expansion at second order. In the conventions of the [frozen solver](bigbounce-review.zip) these coefficients are −2α₂ and 2(Ż − H⊥α₂) − ξ₂ − H∥α₂. The second expression sums both transverse rates and the axial rate, including the shift divergence. Match the curvature harmonic and its scaled time derivative to the reference by fixing the cubic tensor pair.
2. Independently choose which of the two scalars has vanishing fourth harmonic at fourth order. Solve for the fourth-mode momentum using the same local constraint inversion as in the paper. Match curvature and its scaled derivative again at fifth order. Other free higher-order initial variables remain zero, including the fourth-order mode-two pair. These choices constrain specific harmonics only.
3. Integrate from the early event to the exit with no intermediate projection. Neither the matching nor the choice of momentum uses the future state. The wave selection and validation phases do use prior results.

The local momentum derivative for either scalar has the same form at both orders. With u the momentum unit divided by volume, the lapse slope is d = Du/C in the draft's notation. The warp rate slope is Dd and the shift divergence slope is u + (D−B)d. Thus the kinetic and expansion slopes are −2d and −u − 3bd/2. The code checks the lower-order slopes by independent unit shifts, checks the prescribed coefficients and matches all four initial readout components.

## Direct numerical checks

At the wave selected in the draft (0.61288012 radians), hold the lower-order expansion condition fixed. Both alternatives have the same leading gap 5.43791 × 10⁻⁵. Its derivatives are −2.03790 × 10⁻⁶ and +3.24084 × 10⁻⁶. With the lower-order kinetic condition both derivatives are negative. The contrast thus survives one early-only prescription and fails another.

| Second order | Fourth order | Gap derivative at 0 rad | Gap derivative at 2.3 rad |
| --- | --- | ---: | ---: |
| Kinetic | Kinetic | +3.6601 × 10⁻⁴ | +1.8822 × 10⁻⁴ |
| Kinetic | Expansion | +1.4738 × 10⁻⁵ | −2.3269 × 10⁻⁵ |
| Expansion | Kinetic | +1.9078 × 10⁻³ | +3.2732 × 10⁻⁵ |
| Expansion | Expansion | +4.8129 × 10⁻⁴ | −8.4592 × 10⁻⁶ |

## Counting angles

Write the difference of the reduced output pairs as G + σW through first order in squared amplitude σ. For nonzero G the derivative of its length has sign G·W. The second-mode initial momentum p is quadratic in the two coordinates (cos θ, sin θ). At cubic order the alternative changes only that scalar momentum and its tensor compensation. The difference in scalar evolution is linear in p, and it couples once to the common fundamental wave. Consequently G = pL for a linear vector L. The fifth-order difference W is homogeneous of degree five by the order hierarchy and the fixed background coefficients of each local inversion. The sign at nonzero gap is therefore the sign of p times the sextic L·W. When only order four changes, p is common and drops out of the comparison of signs. Exclude zeros of p itself, where the norm derivative formula divides by zero.

Fit the two components of W at six phases per solver. Fit p and L by least squares. After dividing each even form by the appropriate even power of cos θ, isolate real roots of the polynomial in tan θ with coefficients rounded to 12 significant digits. Check the leading coefficients to exclude a root at π/2. Translate to one half-turn and test the signs between adjacent roots. Exact isolation applies only to the rounded polynomials.

The two fits use different nodes. Across 19 solver and phase combinations (18 distinct angles, 95 forward trajectories), both fits agree with every direct sign. Every fitted opposite-sign interval wider than 10⁻⁵ radians contains a direct evaluation. Some roots nearly coincide. In particular, do not interpret the fitted sliver near 1.10782 radians as a resolved physical interval. The totals include those slivers. The common wave, equations and software make this an internal check. No dynamical mechanism selects either initial condition, no finite-amplitude remainder is bounded and no observational effect is inferred.

## Replay

Use Python 3.12, the [kit dependencies](REFEREE.md) and SymPy 1.14. Run from this directory with a fresh output folder.

    mkdir early-run
    shasum -a 256 -c bigbounce-review.zip.sha256
    unzip -q bigbounce-review.zip -d early-run
    python -B forward_data.py early-run/bigbounce-review early-run > early-run/raw.txt
    python -B forward_data.py early-run/bigbounce-review early-run controls >> early-run/raw.txt
    python -B forward_map.py early-run/raw.txt

The [forward driver](forward_data.py) uses a temporary copy of the kit's quintic solver with a different experiment entry point. Its callback never calls the backward solver. [Raw data](forward-data.txt) give solver, phase, two conditions, two initial scalar momenta, leading gap, gap derivative and the four exit components. Reference rows list only the exit components after the base tag. [Map code](forward_map.py) · [Results](forward-map.txt) · [Plot script](plot_forward.py). The plot uses the saved raw data.
