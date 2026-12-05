# A switch between interior solutions in a bounded cosmology fit

The primary joint fit can jump even when it stays well inside its allowed range. In northern development mock1, low-latitude phase 472016, adding counting noise continuously to the input spectrum moved the global minimum from approximately −13.03 to −95.92 at 93.09% of the archived perturbation. Both amplitudes fit equally well at that point. The experiment used the previously released synthetic occupancy of one count per support site and a high-minus-low input contrast of +100 in fixed-response amplitude units.

![The fitted amplitude jumps as two interior minima exchange rank. The right panel shows their equal depth at the switch.](interior-switch.png)

Independent direct evaluation of the original 18-coordinate weighted loss on a 0.01-unit grid gives a separation of 82.89 units and a loss difference below 0.00000005. The analytic separation is 82.89457. The two halves of the plot use the same color for the same solution. The interpolation is a numerical diagnostic between two observed simulation outputs.

| Results over 32 paired phases, 64 regional fits | Occupancy 1 | Occupancy 0.1 |
|---|---:|---:|
| RMS change in the fitted contrast from the continuous input | 39.12 | 181.68 |
| RMS error predicting that change from its local derivative | 21.05 | 417.53 |
| RMS error after clipping each regional prediction to the original bounds | 21.05 | 158.06 |
| Conditional 95% bootstrap interval for clipped RMS error | 13.57–28.27 | 116.22–198.97 |
| Regional fits ending at a bound | 0 | 11 |
| Paths with a verified switch between two interior minima | 1 | 3 |

At lower occupancy the three verified jumps spanned 173.70–211.25 units. The linear prediction crossed a regional bound 26 times. Even after clipping, its RMS regional error among fits ending in the interior was 82.25. A count of endpoint bound hits alone would miss the mechanism in the figure. Inspecting competing minima is warranted for this recovery experiment. Its frequency on other catalogue realizations remains open.

**Derivation.** Use the original diagonal training scales to whiten the spectra. For dimensionless amplitude x = f/100, write the modeled spectrum as a + bx + cx² and the path as y₀ + tv. At an interior minimum the residual r is orthogonal to the slope u = b + 2cx. The derivative at the initial fit is dx/dt = (v·u)/(u·u + 2r·c). Finite differences through the original bounded optimizer verify it, including the curvature term.

The loss is a quartic with fixed leading coefficient A = c·c. Shifting the origin to m = −(b·c)/(2A) eliminates the cubic term. Two distinct interior minima can tie only when the shifted quartic is even. Solve L′(m) = 0 for t, then require L″(m) < 0. The two minima are m ± √[−L″(m)/(4A)]. The calculation checks that both are strictly inside the bounds and that the original global fit selects opposite minima on the two sides. It counts only verified interior switches. The bootstrap resamples phases with low and high latitude together and keeps the training set fixed.

[Prespecified test](protocol.md) · [Results and phase IDs](results.json) · [Exact replay](check.py) · [Independent loss-grid figure](plot.py) · [Source counting experiment](../README.md). Run `python check.py` with NumPy and SciPy and `python plot.py` with NumPy and Matplotlib.

## Does this happen on the native tracer positions?

Yes. All 512 regional fit paths in the [matched native-position experiment](../profile-recovery) finished inside the bounds. Twelve paths nevertheless crossed a pair of equal-depth interior minima. These are paired simulations on one northern mock geometry. The same phase is reused across selections and noise models.

| Input high-minus-low contrast | Site distribution | Interior switches / regional paths | Largest jump in fitted amplitude | RMS error of local contrast prediction |
|---|---|---:|---:|---:|
| 0 | Native tracer positions | 2 / 128 | 124.06 | 41.55 |
| 0 | Selection support | 4 / 128 | 185.85 | 42.68 |
| +100 | Native tracer positions | 5 / 128 | 250.62 | 55.43 |
| +100 | Selection support | 1 / 128 | 97.15 | 34.58 |

![On the high-latitude native mask for one injected phase the best fit jumps from about +61 to −189 as the counting perturbation increases.](matched-interior-switch.png)

For the largest of the five native +100 switches, high-latitude phase 472061, the analytic tie occurred at t = 0.924034. An independent scan of the original objective on a 0.01-unit amplitude grid found minima at −189.40 and +61.22, differing in weighted loss by 3.2×10⁻⁹. At the final noisy spectrum the global optimum was −193.25; the competing +60.59 solution was 38.07 weighted-loss units above it. Equal depth pertained to the intermediate input. The weights are fixed training scales, so that gap has no calibrated probability interpretation. This diagnostic explains how the mean over phases can recover the injection while individual estimates move discontinuously. The measured aggregate switch counts do not establish a difference in population rates between geometries. These are numerical transitions along a specified interpolation between mock spectra, not jumps in the physical sky.

[Transfer protocol](matched-protocol.md) · [Every detected switch](matched-results.json) · [Replay](matched.py). Run `python matched.py` and `python plot.py --matched`.

The quadratic dependence of tracer power on the PNG bias response is established in the DESI analysis. This experiment contributes measured locations and sizes of switches for a particular mask, noise model and bounded fit. [DESI 2024 LRG and QSO analysis, Eq. 2.1](https://arxiv.org/abs/2411.17623)
