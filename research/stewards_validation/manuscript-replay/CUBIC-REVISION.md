# Cubic review candidate · December 12

[Revised paper](cubic-exterior.pdf#page=5) · [Source package](cubic-exterior-source.tar.gz) · [Checksums](cubic-exterior.sha256) · [Builder](cubic_exterior.py) · [Frozen paper](cubic-review.pdf) · [Axial companion](AXIAL-REVISION.md)

## Decision for review

Section V.C asks how precisely the early data must be prepared on a modified exterior. The earlier matching argument establishes freedom in the initial state. The new calculation measures the effect of a specified error in that state. At the earlier start, coordinated errors of roughly 16 parts per million can cancel the reference signal. At the later start on the same modified geometry, that threshold is roughly 35.5%. The same error distribution has not been transported between starts.

[The full replay](BRIDGE-FULL.md) separates a matched linear wave from higher-order matching. [The sensitivity calculation](BRIDGE-SENSITIVITY.md) distinguishes the four-coordinate inverse condition number from errors in the one measured coefficient. This is a conditional statement about one reconstructed packet in a truncated system. The large sensitivity warrants an independent higher-precision replay before promoting the numerical threshold.

## Verification

Run `python -B cubic_exterior.py new-output-directory` with the TeX environment used for the axial candidate. The builder checks both original packets against the frozen manifest, patches the cubic source in memory, creates a separate archive and typesets two clean extractions. BibTeX reproduced the packaged bibliography. Both PDFs matched byte for byte. Seven pages, three figures and four tables were inspected. Earlier figure placement warnings were resolved by queuing the figures and verification table earlier. No overflows or unresolved references were reported. All 18 distinct PDF destinations returned HTTP 200. The archive contains typesetting inputs. Computation is linked separately.

This is a draft pending author review. Full external replication, novelty assessment, author and contribution confirmation, submission authorization and public identifiers remain open.
