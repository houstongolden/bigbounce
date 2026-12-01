# Reproducibility manifest -- P1N (directive Q2)

Theory note; every derived statement is backed by an exact-arithmetic symbolic
script. No external data, no APIs, no GPU.

## 1. External data sources

None. All inputs are the action, field content and gauge conventions stated in the paper.

## 2. Scripts (all in the repository at commit `ded46bc5df8d39bbaac7bfbee16b07f0376bab34`, the pin used in the paper)

| Script | Certifies | Documented runtime |
|---|---|---|
| `arxiv/scripts/dim4_parityodd_enumeration.py` | enumeration of rule-admitted dimension-four parity-odd densities | not recorded; rerun at click time (CHECKLIST step 1) |
| `research/theory_audit/fierz_adjudication_2026_08_05.py` | 5x5 Fierz matrix in both signatures; scalar-channel coefficient of the NJL coupling G_s | not recorded; rerun at click time |
| `research/theory_audit/operator_basis_adjudication_2026_08_07.py` | operator-basis Gram certificate, null space, relation verdicts | about 3.5 min (stated in its .md report) |
| `research/theory_audit/ech_torsion_onshell_2026_08_08.py` | on-shell torsion solve, irrep decomposition, six curved configurations | about 4 min (stated in its .md report) |

## 3. Compute venue and cost

Local CPU (laptop), pure `sympy`, exact rational arithmetic. Cost about $0.
Environment: Python 3 with `sympy`. `sympy` is not installed on the machine that
built this kit, so the scripts were NOT re-executed here; record the `sympy`
version at the click-time rerun.

## 4. Manuscript build

`arxiv/paper1bc_ech_note/main.tex` + `references.bib`, class `revtex4-2` (`aps,prd,twocolumn`).
Build: `pdflatex main && bibtex main && pdflatex main && pdflatex main`.
Verified for this kit (2026-11-30, isolated scratch copy): 12 pages, 0 undefined references.
The arXiv tarball's `main.tex` is byte-identical to the repository source (see ARTIFACTS.md for the hash).

## 5. Reproduction cost summary

| Item | Venue | Wall-clock | Cost |
|---|---|---|---|
| Four symbolic scripts | local CPU | roughly 10 min total (two of four timings recorded) | $0 |
| Manuscript build | local CPU | under 1 min | $0 |
