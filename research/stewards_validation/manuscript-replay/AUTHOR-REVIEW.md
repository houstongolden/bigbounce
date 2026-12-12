# BigBounce author review · December 11, 2026

The PDFs and sources below are matched review copies. Both retain the proposal date and pending-review metadata. Do not submit these files as final manuscripts. The author branch [#44](https://github.com/houstongolden/bigbounce/pull/44) still has the earlier drafts at 7198aeb0. The scientific extensions and both review PDFs are frozen at [85db7d99](https://github.com/houstongolden/bigbounce/commit/85db7d99bb22dbfffc14be025daa7b9775352027).

## 1 · Axial transfer

[Read five pages](axial-review.pdf) · [Source archive](axial-review-source.tar.gz)

The six matched roots are conditional on this reconstructed branch, axial sector and clock prescriptions. Assess whether the clock assumptions and the perpendicular instability are prominent enough, and whether the interval argument can be reproduced independently. Resist generalizing to all propagation directions.

## 2 · Cubic response

[Read six pages](cubic-review.pdf) · [Source archive](cubic-review-source.tar.gz)

Use this version for Section V and Table III. It supersedes the earlier review copy. Under the stated identification a literal reset fails the area continuity test. Separate histories give opposite correction signs at one selected exit. The result changes with the measurement window. Review the selection of the wave, the physical preparation question and the missing finite-amplitude bound before adopting that claim.

## Evidence and remaining decisions

[Reproduction kit](bigbounce-review.zip) · [Numerical challenges](REFEREE.md) · [Metadata and hashes](review-sources.json)

The two source-only archives contain the TeX manuscript, bibliography source, compiled bibliography and only the figures referenced by that manuscript. Each extracted archive rebuilt the corresponding PDF byte for byte on TeX Live 2026. BibTeX regenerated the packaged bibliography using the REVTeX control file created by the first LaTeX pass. The cubic log reports delayed float placement. All figures and tables were present in the six-page rendering. No undefined references or overfull boxes appeared. This is local evidence. The [arXiv TeX environment](https://info.arxiv.org/help/submit_tex.html) must still be checked at submission.

Reproduce from the checkout using the [kit dependencies](REFEREE.md) and BibTeX. Use new output directories.

    unzip bigbounce-review.zip -d work
    python -B work/bigbounce-review/referee.py papers work/build
    python -B review_sources.py work/build/papers work/source-check

The recorded author and affiliation are inherited. Author responsibility for the derivations, citations, AI disclosure and text still needs confirmation. Independent replication and scientific review remain open. For each adopted draft, reconcile the author branch, remove review markings, confirm metadata, license, category and endorsement, rebuild and inspect the resulting files, then obtain explicit author approval for the exact submission. Track archive receipt, announcement and journal review separately.
