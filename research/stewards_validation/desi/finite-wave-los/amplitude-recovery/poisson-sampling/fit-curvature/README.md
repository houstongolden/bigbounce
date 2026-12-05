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
