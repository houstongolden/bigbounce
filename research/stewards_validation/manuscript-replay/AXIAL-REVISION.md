# Axial revision for author review

[Six-page revision](axial-readout.pdf) · [Typesetting archive](axial-readout-source.tar.gz) · [Checksums](axial-readout.sha256) · [Original axial draft](axial-review.pdf) · [Original cubic draft](cubic-review.pdf)

**Proposed decision.** Use Section II.D to connect the regular transfer equations to the question about what can be measured. Keep the [directional treatment](direction.pdf) as a technical supplement for now. Confirm author responsibility, contribution disclosure and the clock interpretation before submission. No manuscript has been submitted by this revision.

## What changes

The new abstract, Sections II.D and II.E and conclusion explain why a curvature snapshot and its velocity lose a datum. A second reading of normal expansion on the same uniform-field slice restores it. The [determinant calculation](EXPANSION-READOUT.md) includes the more general even-sector identity, with an additional polarization rate required away from the axis. The paper limits its derivation to the axial scalar. One expansion reading alone still cannot reconstruct a generic state.

The isotropic cubic return is credited to earlier work. The proposed addition is the explicit simultaneous geometric reconstruction in this convention, with a tested nonvanishing determinant across the full internal interval. Establishing priority, verifying the action independently and assessing physical access to these quantities remain open.

Section II.E also limits the instantaneous cancellation. For sufficiently short symmetric averages and changing X the lapse and kinetic perturbation require distinct center times to vanish for all initial states. The [fixed-slice check](WINDOW-FIXED.md) extends the argument to skew windows and evaluates the kinetic residual at all 24 lapse settings. No detector model is assumed.

Section II.F explains why [synchronization at entry](ELAPSED-SLICE.md) permits a second reconstruction using spatial curvature and kinetic density on a common equal elapsed-time slice. It requires the clock history. Section II.E bounds the [principal phase](AXIAL-PHASE.md) of both tuned waves below 0.000018 radians inside the calculation. External preparation remains open.

## Overlap audit

| Issue | Axial II.D and V | Cubic V and VII |
| --- | --- | --- |
| Unknowns | One linear scalar pair at a fixed axial mode | A free second-harmonic pair plus the compensating cubic tensor pair at fixed linear data |
| Input | Curvature and field-slice normal expansion in II.D, expansion alone in V | Third curvature harmonic and its field derivative on a fixed cut |
| Inference | The pair in II.D determines the linear state. The one-number question in V depends on two events and the clock. | Two matched projections determine the cubic pair only after choosing the second-harmonic pair. |
| Failure to avoid | Equating a determinant near one with small reconstruction error | Interpreting the 446.6 ratio as amplification through the bounce |

The cubic source reports that 0.999973 of the exit gap was already present at the cut in the direct versus reset comparison. That result concerns preparation. The matched and uninterrupted examples answer different questions. No axial determinant or angular stability claim should be counted again as a cubic result. A suitable cross-reference in the cubic discussion would be “An instantaneous linear reconstruction uses curvature and normal expansion together. Here we hold two higher-order projections fixed while varying a lower-order pair, so that reconstruction does not remove the preparation freedom.”

## Rebuild

Use Python 3.12 with TeX Live 2026, REVTeX and BibTeX in this directory.

    python -B axial_readout.py new-readout-build
    shasum -a 256 -c axial-readout.sha256
    cmp axial-readout.pdf new-readout-build/axial-readout.pdf
    cmp axial-readout-source.tar.gz new-readout-build/axial-readout-source.tar.gz

The [builder](axial_readout.py) verifies the original PDFs and source archives against the [frozen manifest](review-sources.json) before deriving a separate source package. Only main.tex changes in the archive. The four figures and bibliography are inherited. Two fresh extractions reproduced identical PDF bytes on the Pro, and BibTeX reproduced the supplied bibliography. The first layout deferred a figure. The revised layout resolves that warning. Six rendered pages, four figures, one table and eighteen unique URL destinations checked. No overfull boxes or unresolved references remain. Some underfull lines and standard REVTeX package notices remain. The archive supplies typesetting inputs. Computational tests are linked separately.

## December 12 sensitivity revision

[Section II.E](axial-readout.pdf#page=3) separates metric amplitude from intrinsic curvature, derives an absolute error budget and identifies a zero of the kinetic response. See [the calculation and failed first bracket](LAPSE-RESPONSE.md). The numerical entry ratios are central estimates. The interval enclosures refer to physical squared wave numbers at the crossing. The revised typesetting archive replaces the earlier review revision. Neither frozen manuscript changed.
