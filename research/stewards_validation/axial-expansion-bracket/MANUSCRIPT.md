# Expansion response across three observer prescriptions

**Recommendation to the axial paper writer.** Retain the 16 sampled transfer matrices as a separate result. Add the paragraph below to the discussion only if the expanded supplement is frozen, replayed and reviewed. Keep the clock construction, interval proofs, moving coincidences and sensitivity tables in the supplement. This extension uses a separately enclosed shear calibration. It does not replace the archived numerical inputs in [the draft](../../../papers/axial-constraint-transfer/main.tex).

## Proposed discussion paragraph

We also ask whether the exit perturbation of the normal expansion is determined by its entry value alone. For a single real axial mode the two quantities are linear functionals on a two-dimensional solution space. Their determinant vanishes precisely when the exit row is proportional to the nonzero entry row. This condition survives a canonical change of variables if the observables are transformed with it. It depends, however, on the physical surfaces being compared. With positive shear calibrated to an incoming shear-to-density ratio of 0.01 and both reference events at the roots of g = 1, each of three prescriptions has one simple response zero in 0 < r ≤ 1 for each correction. The lowest r occurs for ideal freely falling clocks synchronized on the uniform-field entry slice, followed by local uniform-kinetic surfaces and then uniform-field surfaces. This ordering concerns response to the remaining initial degree of freedom at fixed incoming expansion. It places no initial-state condition and implies no vanishing power.

## Supplementary table

Here r is the physical longitudinal entry wavenumber divided by the absolute entry mean Hubble rate. The kinetic clock uses separate regular local surfaces through each event. Proper time uses equal elapsed time from the field entry. All measurements use the future normal and the unscaled trace.

| Entry → exit | Mixed | Cubic |
| --- | ---: | ---: |
| Field → proper time | 0.409808 | 0.350791 |
| Field → kinetic | 0.427946 | 0.363348 |
| Kinetic → kinetic | 0.433156 | 0.366931 |
| Field → field | 0.455998 | 0.382334 |
| Kinetic → field | 0.461824 | 0.386191 |

The [clean replay record](TABLE-REPLAY.md) identifies the numerical source revision. The [table check](compare_table.py) validates strict ordering and all six decimal places against the [matched](certificate.txt), [crossed](crossed-output.txt) and [proper-time](proper-band-output.txt) replay logs. The [floating check](crossed-check.txt) tests the crossed estimates separately.

The [spacetime divergence check](NORMAL.md) derives the negative Fourier tilt from the future unit normal and checks pure coordinate changes. The two crossed rows are controls. Holding the entry fixed isolates the effect of changing the exit normal and surface. Holding the exit fixed changes which perturbations count as having equal incoming expansion. Changing field to kinetic at exit shifts r **down** for either entry choice. Changing field to kinetic at entry shifts it **up** for either exit choice. The matched-clock comparison therefore combines opposing effects **at these reference events**. The kinetic displacement contains the factor y/ẏ. The sign of ẏ changes between endpoints and the tilt coefficient 3Ḣ − q also depends on the event. The calculation does not identify either factor alone as the cause. The [displaced-exit coincidence](CROSSING.md) already rules out strict ordering at every event pair.

## Reproduction and interpretation

- [Matched field and kinetic](DERIVATION.md) · [interval output](certificate.txt). An entry-kernel column tests which part of the two-dimensional transfer the exit row detects.
- [Proper time](PROPER-BAND.md) · [interval output](proper-band-output.txt). This measurement depends on the history of the lapse. We tested the sign of the moving-root derivative for this protocol. This comparison makes no assertion about that sign for other clocks.
- Crossed controls use the same calibration and [linear column equations](proper_band.py). At x = r² initialize ζ = 1 and v = S_in(Δ² + Gq) with the selected incoming clock. Set A_out = S_out(Δ² + Gq) at exit. Test v − A_out ζ and its derivative vₓ − A_out,ₓ ζ − A_out ζₓ. The nonzero exit factor −W_out preserves the zero and simplicity. A positive derivative throughout the band plus strict opposite edge signs proves uniqueness. Run [crossed.py](crossed.py) and [crossed_check.py](crossed_check.py) with the [pinned packages](requirements.txt). The latter propagates both original columns using the differentiated constraint and tests determinants directly in floating point. Both routes assume the same background model and geometric trace. This is a numerical cross-check by the same author.
- [Clock dependence](CLOCKS.md) · [prior art](PRIOR-ART.md). The two local-clock zeros can coincide at a specially selected exit. A third measurement need not agree. Never present the coincidence as a preferred cosmological scale.
- Keep the caveats about calibrated versus nominal shear, positive-profile sign, oblique instability, exterior matching, ultraviolet validity, and the absence of a state or data comparison. This branch is a proposed research supplement. External replication and scientific priority remain open.

[MPFR replication](MPFR.md) checks the six matched clock values with a separate interval backend. It shares the underlying equations and author.

## Clock assumption for the writer

The elapsed-time calculation assumes freely falling probes minimally coupled to the reconstructed metric with negligible stress energy. The determinant compares two specified expansion measurements. Changing the entry prescription changes the set of inputs at equal measured expansion. Changing the exit prescription changes the measurement itself. A zero says that the exit row is proportional to the entry row on this linear solution space. The [test-clock sensitivity calculation](COUPLING.md) varies only the history of an elapsed probe while keeping the endpoint units and entry measurement fixed. Restrict the ordering claim to the reference prescriptions.
