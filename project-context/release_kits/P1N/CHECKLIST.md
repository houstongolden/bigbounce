# P1N release checklist -- arXiv note (gr-qc) + Zenodo preprint archive

Nothing has been uploaded, submitted or emailed. All steps below are for Houston.

0. **Decision gate.** `project-context/SSOT/paper-1n/status.md` records "SIGN-OFF HOLD RETAINED" (readiness 85) for v1N.0.9 and notes no board has run on v1N.0.8/v1N.0.9. The 2026-11-30 lineup approval does not by itself lift that hold. Confirm you are releasing v1N.0.9 as-is.
1. (Optional, about 10 min) Rerun the four verification scripts in `ARTIFACTS.md` (needs `pip install sympy`); record sympy version and timings in `REPRODUCIBILITY_MANIFEST.md`.
2. Confirm arXiv endorsement for gr-qc is in place on your account (drafts: `project-context/SSOT/ENDORSEMENT_REQUEST_DRAFTS_2026-07-24.md`). If not, request it first.
3. arXiv > New submission: license CC BY 4.0; category gr-qc, cross-list astro-ph.CO and hep-th; paste title, authors, comments and abstract from `arxiv_metadata.txt`; upload `paper1bc_ech_note_arxiv_v1N.0.9.tar.gz`.
4. Let arXiv compile; compare its PDF with `paper1bc_ech_note_v1N.0.9.pdf` (12 pages, "Dated: September 22, 2026"). Preview, then Submit.
5. After announcement, copy the arXiv ID.
6. Zenodo > New upload: upload `paper1bc_ech_note_v1N.0.9.pdf`; fill from `zenodo_metadata.json` (type Publication/Preprint, CC BY 4.0); add related identifier `arXiv:<ID>` relation "is identical to"; Publish; copy the DOI.
7. Record the arXiv ID and DOI in `project-context/SSOT/paper-1n/status.md`, `site/src/data/papers.ts`, and the review timeline (`site/src/data/reviewTimeline.ts`, standing site-sync rule); then run the Convex `papers` update per directive A.
8. Do not edit `main.tex` for the DOI; the manuscript text is final for this release (any edit would change the arXiv source hash).
