# Clean replay of the observer table

**Scope.** This check covers the ten reference-event roots in [the proposed supplement](MANUSCRIPT.md), the moving proper-time curve and its plotted figure. It does not reproduce every extension in this directory, the manuscript packages or a second physical derivation.

## Provenance

- Pro, Codex, December 11, 2026. Numerical input commit [8ae6e879ab911ba2f78e70bf3e5514e2719000a2](https://github.com/houstongolden/bigbounce/tree/8ae6e879ab911ba2f78e70bf3e5514e2719000a2/research/stewards_validation/axial-expansion-bracket), supplement Git tree `b61b02844d8084bbf88605992deec40e740644c0`.
- Exported from the supplement directory with `git archive --format=tar HEAD .`. The local tar SHA-256 was `ceccc548b898c5dcc009a2d84cdbd6acb5c80bd11f24b8f18c14b4129ade8d8b`. Use the Git tree for source identity across archive implementations.
- Python 3.12.12 with [pinned packages](requirements.txt) in a pre-existing local environment. The run started with only Python sources, requirements and MANUSCRIPT.md in a new directory. No reference result files were in that working directory. The three interval programs ran concurrently on CPU. The checks compared generated outputs to the separately extracted reference. No remote compute or hosted model is required for numerical replay.

## Reproduce

From this directory with the pinned interpreter on PATH, choose an unused output directory.

    PYTHON=python3 sh replay_table.sh ../observer-replay

The script runs the same generators sequentially, refuses an existing output directory and keeps partial results on failure. It also runs the stricter table checker and eight mutation controls added after the original archive. A failed byte comparison may reflect platform differences in printed precision, rendering or solver roundoff. Investigate the numerical enclosures and model labels before accepting any discrepancy.

The table checker reads proof records. It cannot prove the integration valid by parsing recorded brackets. Run the actual solvers with assertions enabled. The old checker accepted a changed row label and truncated record. The updated checker verifies complete terminal markers, clock direction, model coefficients, column headings, row order, strict interval separation and six-decimal rounding. The mutation controls deliberately alter those inputs in memory.

## Review boundary

Claude Code Sonnet 5.5 reviewed supplied text, source and crossed output without execution. It found no algebraic defect in the crossed controls and flagged shared assumptions, event dependence and the weakness of parsing stored brackets. The numerical replay shares both the original implementation and machine. Independent reproduction and review of the normal-tilt convention remain open.

## Result

The clean run matched all six archived outputs byte for byte. Both table checkers passed on the newly generated logs. The updated checker rejected all eight mutations. The serial wrapper was syntax-checked and tested against an existing directory. The complete scientific run used the concurrent invocation described above.

Generated SHA-256 values follow.

```
153c69640dfce833cb5337db19e65e8d9a55fd9955c1287259d3408ef6c84b06  certificate.txt
fb1b377a375d7dce88ba5fa530e8aa1ce6f07de1c78aee65c20adaf275e7788a  proper-band-output.txt
458caa5684d77a7b5584cf5aa8c2799b95a4d5d452cfd9b53c21bf9e829e13ee  crossed-output.txt
0b0ff9661c049761b1d3d40e90d0733df6c03fe3b17dbf4b84d4baa3880ff988  crossed-check.txt
a478fc505e732b5eb49dc4a28fe163d2d5e6771cdc6e0bcc186ab6c249966570  proper-band.csv
1e5749bab3ea3d00ad450276cbd0a7ecf2f824cfda2e24bb89868a561d214a30  proper-band.png
```
