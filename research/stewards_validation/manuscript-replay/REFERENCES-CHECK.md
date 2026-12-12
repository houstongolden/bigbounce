# Source audit for the two review manuscripts

December 11, 2026 · [Frozen file hashes](review-sources.json) · [Author decisions](SUBMISSION-CHECK.md)

## Evidence checked against the papers

| Draft location in archived main.tex | Primary source | Finding |
| --- | --- | --- |
| Axial 44–60 and cubic 23–31 | [Cai, Easson and Brandenberger, Eq. 15](https://arxiv.org/pdf/1206.2382#page=4) | The antecedent defines a positive profile. Our reconstruction adopts its sign and uses the later parameter values. |
| Same locations | [Ilyas et al., Eqs. 3.1–3.2](https://arxiv.org/pdf/2002.08269v2#page=6), [Eqs. 3.6–3.12](https://arxiv.org/pdf/2002.08269v2#page=7) and [Fig. 3](https://arxiv.org/pdf/2002.08269v2#page=11) | The preprint prints the negative sign. Both polynomial examples appear in the caption. The plotted coefficients do not establish stability of our anisotropic solution. Explicitly cite the preprint version for the sign. |
| Axial 29–33 | [Mironov, Rubakov and Volkova, pp. 5–7](https://arxiv.org/pdf/1807.08361#page=5) | An apparent singularity after eliminating constraints can coexist with regular perturbations. The axial extension needs its own argument. |
| Cubic 227 | [Xue et al., Figs. 13–14](https://arxiv.org/pdf/1308.3044#page=26) and [Figs. 17–18](https://arxiv.org/pdf/1308.3044#page=29) | Earlier simulations tracked higher Fourier components of integrated expansion. The observable in this draft is a projected intrinsic curvature. |
| Cubic 227 | [Arroja et al.](https://arxiv.org/abs/0907.3618) and [Nishi et al.](https://arxiv.org/pdf/1401.1045#page=5) | These works address transition matching. Our comparison of initial data on a common slice does not establish junction conditions. |

A related [Zhu et al. preprint, Eqs. 2.4–2.5 and Sec. 3](https://arxiv.org/pdf/2108.01339#page=4) also prints a negative profile and later discusses reaching unity. Its potential parameter differs. This tension warrants careful attribution. We have not established the implementation used in either study, whether journal versions differ, or priority for a correction. Retain the positive choice and label the reconstruction explicitly. Convert the three inline literature links on cubic line 227 into formal bibliography entries in an adopted revision.

## File-level verification

Run `python -B audit_references.py` here with Git history, curl, Poppler and network access. [The audit](audit_references.py) checks both PDFs and source hashes, citation keys, compiled bibliography entries and equality of source and PDF link sets. It compares DOI titles, ordered surnames and years with Crossref. For each pinned GitHub file it compares public bytes with the named Git object. For each directory it compares a named representative file, not every item.

[Results](references-checked.txt) cover 11 distinct axial PDF destinations and 15 cubic destinations, three unique formal references, seven pinned file links and four directory samples. The unpinned repository home is checked for inclusion only. This check establishes neither scientific priority nor independent replication.
