# Incoming-state dependence of the cubic curvature harmonic in an axial DHOST bounce sector

**Abstract.** On one finite, axially symmetric Bianchi I DHOST bounce branch, the outgoing intrinsic-curvature third harmonic depends on the incoming nonlinear state even with the same linear wave. Carrying all 14 variables across either restart leaves the harmonic unchanged at the measured precision. Keeping only the linear pair and resetting the higher-order data on the contracting g=1 slice lowers the harmonic by a factor of 446.6. At fixed lower-order data and cubic canonical momentum, changing the incoming transverse third-harmonic coordinate produces an affine response and permits cancellation of this one outgoing coefficient. No observational claim is made.

## Build
```sh
latexmk -pdf -interaction=nonstopmode main.tex
```

## Reproduce
```sh
OPENBLAS_NUM_THREADS=1 ~/Code/.venvs/bigbounce-papers/bin/python -B code/verify_transport.py
~/Code/.venvs/bigbounce-papers/bin/python -B code/make_figures.py
```

## File map
- `main.tex`, `references.bib` (from `refs_seed.bib`) - manuscript
- `FACTS.md`, `VERIFICATION.md` - source facts and verification report
- `data/` - `results.json`, `verification.json`, upstream input receipts
- `code/` - solver, transport, verification, figure scripts
- `figures/` - PDF/PNG figures
- `arxiv-submission.tar.gz` - main.tex, main.bbl, references.bib, figures/*.pdf
