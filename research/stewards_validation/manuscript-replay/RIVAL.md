# A second scalar harmonic can mimic the fourth

The [window test](TRANSPORT-WINDOW.md) showed that a free tensor alone fits the selected curvature history poorly. A stronger alternative changes that interpretation. Add one initial scalar momentum at harmonic two and allow the tensor pair to adjust. Across eight backgrounds, the fit leaves **less than 0.008%** of the target norm in the central window and **less than 0.23%** in each neighboring window without refitting there. The alternative has different incoming data. It demonstrates a numerical ambiguity within the same axial equations.

![With the incoming tensor pair adjustable, a second-harmonic scalar momentum sharply reduces the residual. Matching the incoming curvature pair instead leaves about nine percent at reference shear.](rival.png)

## Fairness of the comparison

Use the fifth-order difference equations. The target has unit fourth-order scalar momentum at harmonic four, zero initial scalar coordinate differences and zero initial fifth-order tensor difference. It has unit fundamental magnitude in (A,v/ω) at the previously selected direction 1.5491208500882307 radians. A common rescaling of the response cancels from these ratios.

Every competitor has zero mode-four input. H contains the two free third-harmonic tensor columns. P and Z are the responses to unit momentum and coordinate at scalar harmonic two. The fit minimizes the stacked pair norm over a symmetric field window of half-width 0.001 around the reference exit. Use the same fitted coefficients at centers shifted by −0.004 and +0.004. All three windows are disjoint. The denominator in each is the target norm in that window.

| Allowed data | Earlier | Fit | Later |
| --- | ---: | ---: | ---: |
| H alone | 122.16% | 92.28% | 78.52% |
| P alone, initial tensor fixed | 121.26% | 88.16% | 68.44% |
| H and P constrained by incoming curvature and slope | 12.66% | 9.22% | 7.38% |
| H and P freely adjustable | 0.00654% | 0.00753% | 0.22375% |
| H, P and Z freely adjustable | 0.02091% | 0.00123% | 0.02320% |

These values use reference shear. The first two rows isolate each contribution. In the third row solve for H at the incoming slice for each trial P, then fit only the remaining scalar coefficient. Its central residual ranges from 3.56% to 11.47% over the eight backgrounds. The fourth row fits three coefficients in the central window alone. At reference shear its initial tensor coordinate and momentum are about −9.34e−6 and −0.00750 with mode-two momentum 0.578. It violates the initial curvature match. The final row additionally changes the scalar coordinate and can be very ill-conditioned, with condition numbers above 400 million. Even at reference shear its earlier-window error is larger than in the preceding row.

An observation of the late pair alone would need to distinguish extremely similar histories under this family. Actual distinguishability requires an error model and a physical prior on initial data. This test does not address an alternative gravity theory or establish that the two states are identical. The fits use separate coefficients per background. They are numerical controls, not estimates from telescope data.

## Check of the weakest direction

Freeze the DOP853 direction minimizing the absolute residual in the earlier experiment for each background. Integrate that wave directly with tighter tolerances, projecting the velocity and flux products on a spatial grid. At reference shear the predicted free-fit residual 2.0983515e−7 becomes 2.0983507e−7. This is about 0.001% of the corresponding target norm. Weak-direction results are separate from the fixed-direction table. Finding a small absolute response does not optimize its fractional size.

The [additional harmonics](FIFTH-CHANNEL.md) separate the original mode-two rival in the tested windows. The strength of this test depends on which higher modes may enter independently.

## Reproduction

Use the [existing setup](SEVENTH.md). The solver comparison covers 160 fits. The largest relative difference in recorded signal and residual norms is below 9.45e−8. A second path subtracts full fifth-order histories with the frozen DOP853 coefficients at reference shear for three cases in each solver. It includes the fixed-direction momentum and incoming-pair fits and the weak-direction free fit. These share equations and background conventions.

    python -B phase_family.py early-run/bigbounce-review early-run rival > early-run/rival-results.txt
    python -B phase_family.py early-run/bigbounce-review early-run full-rival > early-run/rival-direct.txt
    cmp early-run/rival-results.txt rival-results.txt
    cmp early-run/rival-direct.txt rival-direct.txt
    python -B check_rival.py
    python -B plot_rival.py

[Code](rival.py) · [Checks](check_rival.py) · [Plot](plot_rival.py) · [Fits](rival-results.txt) · [Frozen inputs](rival_frozen.txt) · [Direct checks](rival-direct.txt). Byte comparison assumes the original environment. Fit rows give solver, shear factor, direction choice, rule, angle, predicted free residual, fit condition number, target and residual norms for the central, earlier and later windows, incoming mismatch norm and coefficients in H, P, Z order as applicable. Single-column fits have condition number one. The tensor rule holds the tensor fixed. The entry rule enforces both incoming readout components.
