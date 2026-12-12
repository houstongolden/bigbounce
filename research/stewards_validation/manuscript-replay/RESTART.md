# Equal incoming curvature leaves a choice that changes the first correction

At the reference instant, the sign of the first correction to the [fixed-wave ratio](QUINTIC.md) depends on **which fourth harmonic is preserved at restart**. Even with identical early data, matching area and the scalar kinetic ratio gives a negative slope, while matching area and volume expansion gives a positive one. Both branches agree in third-harmonic curvature and its scaled slope at restart through fifth order. This is a choice of physical data within the reduced model. It is not a change of coordinates on the same solution.

## Keep the early wave fixed

With zero early fourth-order canonical pairs, the following are derivatives with respect to squared amplitude at zero. Q itself has the same cubic value in all three comparisons.

| Field half-width | Q | Keep canonical pair | Match area and kinetic ratio | Match area and expansion |
| --- | --- | --- | --- | --- |
| Instant | 2.0844 | −0.42167 | −0.02814 | +0.11532 |
| 0.0001 | 1.9788 | −0.41693 | −0.04287 | +0.09349 |
| 0.0005 | 1.2440 | −0.32791 | −0.08815 | −0.00075 |
| 0.001 | 0.9798 | −0.28232 | −0.08953 | −0.01925 |
| 0.005 | 0.8361 | −0.27560 | −0.10698 | −0.04551 |
| 0.01 | 0.7988 | −0.26861 | −0.10711 | −0.04824 |

## Also change how the early state is prepared

At the early field event we separately set the fourth-order fourth harmonic of area and one of the two other fields to zero. Other higher-order initial data remain zero. The kinetic condition selects dimensionless P₄ ≈ 9.22916 × 10⁻⁷. The expansion condition selects a value numerically near zero. These differ from the earlier ±0.01 examples, which were freely chosen inputs.

- The instantaneous and narrowest-window signs follow the restart rule in all three early preparations.
- At half-width 0.0005 the expansion restart with kinetic early preparation gives **+0.004258** instead of −0.000754. An initial test that expected all slopes from this width onward to be negative failed here. The second solver and the affine prediction from the ±0.01 controls reproduce the exception.
- At the three widest windows all nine combinations of canonical zero and the two local prescriptions yield negative derivatives. This agreement is limited to the tested set. Substituting +0.01 and −0.01 still gives opposite signs for every restart rule and window.

No inference about finite wave amplitudes, stability or a preferred initial state follows. The calculation changes physical preparation while holding the phase, field clock, matching order, background averaging measure and normalized slope convention fixed.

## Construction

Use the [same reduced action and boundary convention](https://github.com/houstongolden/bigbounce/blob/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence/FOURTH.md). Work in proper axial phase with fixed transverse generators. Only the order-four cosine-four coefficients of the following fields are matched. Lower harmonics can differ. The order-four mode-two canonical pair is carried unchanged. The order-two scalar pair is cleared on the altered branch.

With Z the order-two mode-two warp, W₄ the order-four mode-four warp, α₂ and β₄ the corresponding lapse coefficients, the area and kinetic coefficients are 2W₄ + Z² and −2β₄ + 3α₂²/2. The third candidate is the volume expansion (2a+c)/N of the field normal. The [code](quintic.py) includes shift advection and the lapse product when projecting expansion.

First set W₄ from the area condition. At fixed W₄ let u denote the momentum unit divided by volume, and b the background braiding coefficient in the pinned action. The lapse derivative with respect to P₄ is d = Du/C. The kinetic and expansion momentum derivatives are −2d and −u−3bd/2 respectively. The latter follows by adding twice the transverse rate and the axial rate, including the shift constraint. Neither denominator vanishes at the two events used here. Solve this affine equation for P₄, then rematch the fifth-order tensor pair. At zero early canonical input the shifts in restart P₄ are −4.37752 × 10⁻⁵ and −5.97328 × 10⁻⁵ respectively. Matching is local to the cut. It imposes no thin-shell dynamics.

## Reproduction

Use the [pinned replay environment](QUINTIC.md#replay). From this directory run

    python quintic.py . > quintic.txt
    python quintic.py . compare > restart.txt
    python compare_rules.py

[Original runs](quintic.txt) and [additional runs](restart.txt) cover five incoming choices, three restart rules, two integrators and six windows. The [comparison](compare_rules.py) checks solver agreement, invariance of Q at zero, affine interpolation and the observed sign pattern. The two integrators share equations and background. This is a numerical sensitivity study, not an independent reproduction of the field theory.

## Inversion sensitivity and review

Run `python quintic.py . conditioning` to compare the analytic slopes with unit changes of P₄. These slopes depend only on the background. At fixed area, an absolute error of 10⁻¹⁵ in the second target alone would shift the inferred P₄ by the following amounts in model units.

| Event | Kinetic target | Expansion target |
| --- | --- | --- |
| Early | 3.80 × 10⁻¹⁴ | 9.34 × 10⁻¹¹ |
| Restart | 8.95 × 10⁻¹⁴ | 9.14 × 10⁻¹¹ |

These are sensitivity probes, not measured errors. Do not interpret the tiny expansion-selected early P₄ as distinguishable from zero. The replay checks that this probe stays below 10⁻⁹ in momentum at the sampled events and that all background parameters used for tensor rematching agree on both branches. A zero of D would make kinetic inversion singular.

Claude Code Sonnet 5.5 on Pro independently derived the momentum slopes from the supplied text. This was a static check only. Its quoted +5.84 × 10⁻⁶ referred to a different earlier optimization and is inapplicable to Q here. Changing a constant phase origin rotates sine and cosine at fixed frequency. A nonuniform coordinate change can mix different frequencies. The reported harmonics use the fixed proper axial phase and reflection origin throughout. The contour check of the tensor flux probes the expanded coefficients within the shared reduction. It cannot validate the reduction itself.
