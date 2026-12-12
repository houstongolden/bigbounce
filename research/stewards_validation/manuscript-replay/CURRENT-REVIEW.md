# BigBounce author review · December 12, 2026

**Two separate drafts for scientific review. Neither is cleared for submission.** [Download the offline review kit](review-kit.zip) · [Reproduction guide](REVIEW-KIT.md) · [Archive checksum](review-kit.zip.sha256)

| Draft | What to challenge | Remaining scientific work |
|---|---|---|
| [Axial transfer, 6 pages](axial-readout.pdf) · [TeX](axial-readout-source.tar.gz) | Section II.D recovers momentum at a crossing using expansion. The determinant uses half the canonical momentum per background volume. Section V compares six roots under a separate calibration. | Challenge the action reduction and calibration sensitivity independently. Check the [directional evidence](ANGLE-CERTIFICATE.md) before any generalization. Keep the mixed-model perpendicular instability visible. |
| [Cubic harmonic, 9 pages](cubic-exterior.pdf) · [TeX](cubic-exterior-source.tar.gz) | Matching an incoming harmonic and its slope leaves a scalar pair free. Figures 4 and 5 show how the chosen events affect a reset comparison. | Establish which preparation and readout have physical motivation. Quantify omitted orders before making finite-amplitude claims. A pole in the expansion clock is insufficient evidence for an instability. |

The [current pair](https://github.com/houstongolden/bigbounce/tree/436f8641bc7f2ad2771ad10dd6b9be587825b5bf/research/stewards_validation/manuscript-replay) supersedes the earlier review copies for discussion. The [author branch](https://github.com/houstongolden/bigbounce/pull/44) remained at 7198aeb0 during this audit. The linear crossing and cubic preparation problems have distinct claims. Keep the papers separate, cross-reference their shared background and avoid counting their common inputs as independent replication.

## What was tested

- Pro CPU, Codex. The two source archives contain one TeX entry point each, bibliography source and output, and all four and five referenced figures respectively. The PDFs and bibliographies rebuilt byte for byte in isolated directories with TeX Live 2026. The rendered pages were inspected and all 41 distinct link destinations returned HTTP 200. The URL check establishes reachability only.
- The selected [offline checks](REVIEW-KIT.md) matched all three baseline receipts in 15.8 seconds and the additional symbolic, MPFR and numerical reference logs in 310.5 seconds. Two ZIP builds were identical. All 54 listed file hashes passed after extraction. The same code and data were used across the checks. No independent human replication or peer review is implied.
- Claude Code Sonnet 5.5 read both full TeX drafts before the final editorial adjustments. It questioned the momentum normalization, the presentation of the 446.6 ratio and the reach of the perturbative conclusions. The revisions state the normalization, distinguish seven baseline checks from the clock comparison and lead with the matched preparations. Further review is needed. The mixed-model concern is distinct from the cubic-only angular certificate.

## Submission status

The draft author is Houston Golden and the draft affiliation is BigBounce Lab / Hubify, independent research. Confirm the human contributions, authorship, affiliation, scientific scope, citations and [AI disclosure](SUBMISSION-CHECK.md) per paper. Independent assessment of priority remains open.

The [metadata guidance](https://info.arxiv.org/help/prep.html) specifies ASCII and a 1,920-character abstract limit. The kit's draft abstracts have 1,363 and 1,445 characters. Check the final metadata again when accepting the text. The ZIP is for reviewers. For submission prepare each adopted [TeX source](https://info.arxiv.org/help/submit_tex.html) separately after removing the review markings. Confirm the category, [endorsement](https://info.arxiv.org/help/endorsement.html), license and distribution rights. Verify arXiv's actual render separately from the local builds. Obtain explicit author authorization for the final files and destination. Track submission receipt, identifier, public announcement, journal review and acceptance independently. No upload was made.
