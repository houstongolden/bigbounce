# BigBounce author review · December 11, 2026

**[Current paper pair and publication audit](CURRENT-REVIEW.md)** · [Offline review kit](review-kit.zip). The five- and six-page originals below are retained for comparison.

The PDFs and sources below are matched review copies. Both retain the proposal date and pending-review metadata. Do not submit these files as final manuscripts. The author branch [#44](https://github.com/houstongolden/bigbounce/pull/44) still has the earlier drafts at 7198aeb0. The axial PDF is unchanged. The cubic revision supersedes ffd146cb after [adversarial review](REVIEW-FINDINGS.md). Use the source and PDF hashes in the metadata below to identify this pair.

[Author decisions and proposed disclosure](SUBMISSION-CHECK.md)

[Shared background proof proposed for review](PROFILE.md) · [Reference verification](REFERENCES-CHECK.md)

## 1 · Axial transfer

[Read five pages](axial-review.pdf) · [Source archive](axial-review-source.tar.gz)

The six matched roots are conditional on this reconstructed branch, axial sector and clock prescriptions. Assess whether the clock assumptions and the perpendicular instability are prominent enough, and whether the interval argument can be reproduced independently. Resist generalizing to all propagation directions.

## 2 · Cubic response

[Read six pages](cubic-review.pdf) · [Source archive](cubic-review-source.tar.gz)

Section V now distinguishes the absolute separation between two scaled signals from the separation divided by the carried signal. The earlier text left the averaging claim ambiguous. These derivatives are with respect to squared amplitude at zero for one selected wave. Widths are in field coordinates.

![The absolute gap derivatives stay on opposite sides of zero. The expansion ratio derivative crosses zero near field half-width 0.0004905.](window-gap.png)

[Regenerate the plot](plot_gap.py)

| Measurement | Kinetic matching | Expansion matching |
| --- | ---: | ---: |
| Instantaneous absolute gap | −4.584 × 10⁻⁷ | +2.376 × 10⁻⁶ |
| Absolute gap, centered half-width 0.001 | −7.637 × 10⁻⁷ | +3.015 × 10⁻⁶ |
| Relative gap, same centered window | −0.08953 | −0.01925 |
| Absolute gap, earlier-only width 0.005 | +8.902 × 10⁻⁹ | +8.898 × 10⁻⁷ |

**Why the distinction matters.** Symmetric averaging retains opposite absolute signs on both numerical interpolants through half-width 0.01. The earlier-only average crosses a boundary near width 0.004192. The direction of change therefore depends on when the signal is measured. [Numerical output](window-results.txt) · [Window replay](REFEREE.md#symmetric-and-earlier-only-windows) · [Sensitivity to the choice of norm](METRIC.md).

**New challenge outside the PDF.** [Forward-only initial data and phase map](FORWARD.md) reproduce a sign contrast without targeting the later cut. The contrast occupies a minority of the fitted phase circle and depends on the early constraints. This test changes the matching event. It does not establish how nature prepares these waves.

**Further limitation.** [Varying the previously fixed scalar pair](FREE.md) can erase the sign contrast. A common change preserves the difference of slopes. Independent choices can even match the full exit pair through fifth order. The companion tests a second measurement to expose this ambiguity.

The [fixed 16-phase validation](HELDOUT.md) favors retaining the original measurement as a control. The proposed later time sometimes makes the preparations harder to distinguish. The exploratory three-time comparison depends strongly on the allowed input adjustment.

[Comparison with all three pairs](PAIRS.md) on 16 further phases finds multiple changes of winner as the input cap varies. The unlimited result does not justify an unconditional recommendation to add a third time.

[Internal critique and fixed-radius test](DESIGN-REVIEW.md) support keeping the design comparison in the supplement. A large unrestricted ratio does not establish physical distinguishability.

**New [seventh-order challenge](SEVENTH.md).** The frozen exit cancellation fails at the next order in four tests. Two additional free initial coefficients restore it at one time. The two-time seventh-order residual depends on holding the initial sixth-order fourth harmonic fixed. [Releasing it](MODES.md) nearly cancels that coefficient at both times. The fifth-order mismatch survives. [Matching area and kinetic ratio](MATCHING.md) fixes the free scalar pairs. Controlling the incoming fundamental then matters in all four tests. This is a differential series calculation. The nonlinear remainder and physical preparation remain open.

**[Geometric preparation](GEOMETRIC.md).** Matching incoming log strain and shear in all three retained harmonics removes the later fit freedom in four cases. The fifth-order residual increases by factors of about 250 and 3,895. A separate phase near 2.15188 radians makes the initial slope equation incompatible in this family. This is a conditional limitation of the matching prescription. The [six-background check](PHASE-FAMILY.md) derives the compatibility criterion and shows that the failure occurs on the incoming slice alone. Keep this in the supplement. The [propagation control](PROPAGATION.md) finds a sign change in the exit slope ratio when the wave direction follows the matching failure. It disappears at fixed direction on the sampled backgrounds.

Review whether the measurement and initial states are physically motivated. A literal reset fails area continuity under the fixed identification. The calculations use distinct uninterrupted trajectories. Both solver orders share equations. The spline tests do not certify the underlying flow, and the finite-amplitude remainder remains unbounded by this calculation.

The [competing scalar fit](RIVAL.md) reduces the central residual below 0.008% at fixed wave direction when incoming tensor data can change. The initial curvature match is then lost.

The [additional harmonics](FIFTH-CHANNEL.md) separate the original mode-two rival in the tested windows. The strength of this test depends on which higher modes may enter independently.

## Evidence and remaining decisions

[Reproduction kit](bigbounce-review.zip) · [Numerical challenges](REFEREE.md) · [Metadata and hashes](review-sources.json)

The two source-only archives contain the TeX manuscript, bibliography source, compiled bibliography and only the figures referenced by that manuscript. Each extracted archive rebuilt the corresponding PDF byte for byte on TeX Live 2026. BibTeX regenerated the packaged bibliography using the REVTeX control file created by the first LaTeX pass. The cubic log reports delayed float placement. All figures and tables were present in the six-page rendering. No undefined references or overfull boxes appeared. This is local evidence. The [arXiv TeX environment](https://info.arxiv.org/help/submit_tex.html) must still be checked at submission.

Reproduce from the checkout using the [kit dependencies](REFEREE.md) and BibTeX. Use new output directories.

    unzip bigbounce-review.zip -d work
    python -B work/bigbounce-review/referee.py papers work/build
    python -B review_sources.py work/build/papers work/source-check

The recorded author and affiliation are inherited. Author responsibility for the derivations, citations, AI disclosure and text still needs confirmation. Independent replication and scientific review remain open. For each adopted draft, reconcile the author branch, remove review markings, confirm metadata, license, category and endorsement, rebuild and inspect the resulting files, then obtain explicit author approval for the exact submission. Track archive receipt, announcement and journal review separately.
