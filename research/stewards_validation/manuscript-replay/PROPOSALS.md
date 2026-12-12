# Review copies for the manuscript writer

[Axial transfer and clock choice](axial-review.pdf) · [Matched incoming curvature](cubic-review.pdf)

Both proposals start from [the two archived manuscripts](README.md) at 7198aeb0. They are separate review copies. No edits were made to the manuscript branch. The date and PDF subject identify the review status. The byline is carried over for comparison. No author sign-off, external referee decision, upload or public identifier is implied.

## What changed

- **Axial, Sec. V and Fig. 4.** Compare five pairs of entry and exit measurements, with the three matched choices verified by a second interval arithmetic implementation. The new plot uses the [clock table](../axial-expansion-bracket/MANUSCRIPT.md). The separate calibration and minimal clock assumption matter.
- **Cubic, Sec. V and Fig. 3.** Compare the reset experiment with matching both initial curvature and its field derivative. Bars separate the two terms of the geometric measurement. The source is the [matched control](https://github.com/houstongolden/bigbounce/blob/190a13522684c3ae56db82bf087698e926ee631a/research/stewards_validation/cubic-clock-persistence/MATCHED.md). The last and first totals agree only at the displayed resolution.
- Both proposals revise the title, abstract and disclosure. The manuscript writer retains the decision to incorporate each result. Rebuild the official archives after any adoption. Maintain the distinction between model-assisted checks and replication by another scientist.

## Rebuild

Use a checkout with the pinned objects of drafts 44, 45 and 46, Python 3.12, Matplotlib 3.11.2, NumPy, pdfTeX with REVTeX and Poppler. From this directory run the following with a new output directory under the project workspace.

    python -B check_candidates.py
    python -B candidates.py /path/to/new-output-directory

The builder reads the pinned archives and receipts directly from Git, writes proposed source, generates the vector figures, produces unified text differences, compiles each manuscript three times with shell escape disabled and renders all pages at two resolutions. The original archives remain untouched. This tool assumes the trusted pinned source files. The differences alone do not include the new figures.

## Review response

A Claude Code Sonnet 5.5 review of the first revised texts challenged the verification coverage, interpretation of the tuned momentum and physical scope. The updated proposals add verification rows, state the interval derivative range and root argument, explain the two clock shifts, flag the perpendicular instability in the axial abstract and identify the fitted exit value in the cubic abstract. The displaced exit slope is scaled to the carried slope. Run `python -B exit_scale.py /path/to/existing-scratch-parent` in the NumPy/SciPy environment to recompute the denominator from both archived exit states.

The model reviewed supplied text only. It did not review this later revision, execute the code or establish novelty. The new review copies report a fixed-step cross-check of all six roots and the sensitivity to both phase and restart. The cubic abstract now gives the absolute effect and flags denominator cancellation. The predictor and the baseline verification tables refer to separate pinned receipts. The combined result still needs a single coordinated source release.

[Follow-up tests of the six roots, incoming wave and restart slice](ROBUSTNESS.md)

The numerical checks in `check_candidates.py` read pinned outputs at a47440c2. They compare each fixed-step root with its MPFR interval, check the four restart values and the carried sign change, and independently sample the four fitted cubics at 65,536 phases over a half-turn. A bound on the second derivative controls the distance between a sampled maximum and the continuous maximum of each fitted cubic. This checks the extremization of the fitted functions only. Reproduce the underlying integrations separately using the linked instructions.

The cubic review now includes Table II and the observed solver disagreement. The [proper-time replay](ROBUSTNESS.md#proper-time-reproduction) uses a separately implemented Taylor method. The numerical checker verifies each signed table cell, opposite signs on both sides and agreement of the printed results at two orders. No change to the official manuscript source is implied.

## December 11 · Continuity and fifth-order response

Cubic Sec. V now separates the discontinuous reset from the uninterrupted histories in [Table III](EARLY.md). The new wave was chosen for a large exit ratio. Its Q derivative changes sign between two restart prescriptions, but both slopes become negative in a wider measurement window. The reported zero applies only on the specified interpolation segment. No transition mechanism, observational threshold or finite-amplitude estimate follows. See [restart constraints](RESTART.md) and the [reproduction kit](REFEREE.md). The earlier one-page supplement is a companion to the new text.
