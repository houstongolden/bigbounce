# A complete snapshot can still give very different gains

At a 45° incoming angle and incoming wave number 10⁻⁸ times the absolute entry expansion rate, changing the fixed reference scale μ from 10⁻⁶ to 10⁻² changes the largest entry-to-exit amplitude ratio from about **191,589 to 7.32**. The same linear evolution is used throughout. Each norm has its own maximizing initial state. The weight changes the meaning of unit amplitude.

![At 45 degrees the low-frequency gain depends strongly on the reference scale. At the largest sampled frequencies the curves nearly coincide.](augmented-gain.png)

Both axes are logarithmic. Lines connect six samples per curve and do not bound intermediate values. Left and right panels optimize over different starting surfaces. [Figure code](augmented_plot.py)

## What is being measured?

Use the [constrained readout](EVEN-CROSSING.md) in fixed model units. Its six rows are κζ, κχ, ζ̇, χ̇, α and ξ/κ with κ² = μ² + k². The first five alone lose one dimension at D = 0. All six together have rank four on the constraints. For readout matrices A and B at two times and transfer M, factor A = QR with orthonormal columns. The largest singular value of BM R⁻¹ gives the maximum ratio on the four-dimensional state space. This avoids forming squared normal matrices. Direct propagation of the maximizing vector checks each result.

Three incoming angles, six frequency ratios and three μ values give 54 cases. Each measures entry to crossing, crossing to exit and entry to exit. At each crossing the unit-u column was numerically invisible to the first five rows and visible to the sixth. Splitting the evolution at the crossing changed the full-interval maximum by at most 1.45 × 10⁻¹¹ relative. The two partial gains generally do not multiply to the full gain.

## Independent assembly within the project

* [Field-time integration](augmented_gain.py) and [results](augmented-gain.txt) use the pinned background, explicit position couplings, a joint solve and QR. Run `python -B augmented_gain.py /path/to/bianchi-dhost-axial` as in the [constraint check](ADM-CHECK.md). The last column is the condition number of the crossing readout in the solver coordinates.
* [Proper-time integration](augmented_proper.py) and [results](augmented-proper.txt) use the separate metric expansion, local momenta, a Radau background and LSODA evolution. An SVD of the initial readout supplies a second normalization. Run `python -B augmented_proper.py` beside the field-time output. Run `python -B augmented_plot.py` with Matplotlib to regenerate the figure.

The first probe-based test leaked 8.33 × 10⁻¹² into an axial velocity coefficient expected to vanish at incoming ratio 5,000. Reinstating the exact joint block removed that failure. The first cross-method comparison then missed the 10⁻⁵ relative target at 45°, ratio 10⁻⁴ and μ = 10⁻⁶, reaching 1.134 × 10⁻⁵. Tightening the field-time tolerance alone made the probe-based run impractically slow. We stopped that retry and used explicit mixed and position blocks checked against the probes, with tighter tolerances for both integrations. The maximum relative discrepancy across 162 final comparisons was 9.75 × 10⁻⁷. The changes were made together, so the discrepancy cannot be attributed to a single cause.

The results are sampled and can be ill-conditioned. They supply no numerical upper bound for the continuum and no prediction of primordial power. The finite uniform estimate is for fixed μ and constrained data in the specified gauge. The two implementations share the model and project authorship.
