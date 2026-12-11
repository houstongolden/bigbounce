# Linear Axial Transfer through the DHOST Constraint Zero in an Axisymmetric Bianchi I Bounce Reconstruction

Abstract: Linear axial scalar perturbations of a reconstructed Bianchi I DHOST bounce have a singular eliminated-action
kinetic coefficient C/D^2 at D=0. Using curvature and normalized momentum as state variables gives a regular traceless
two-dimensional system. For four sampled finite axial wavenumbers, two backgrounds and two correction polynomials
(16 transfer matrices) the transfer between two internal slices is regular. The result is internal, linear and axial;
it supplies no spectrum and no comparison with data. See FACTS.md and VERIFICATION.md.

## Build
    latexmk -pdf -interaction=nonstopmode main.tex

## Reproduce (from repository root)
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    ~/Code/.venvs/bigbounce-papers/bin/python -B papers/axial-constraint-transfer/code/verify_transfer.py
    ~/Code/.venvs/bigbounce-papers/bin/python -B papers/axial-constraint-transfer/code/make_figures.py

The pinned Git object 219f8ab74431bd48f064563f0faeb42e515a1984 is required for the replay comparison.

## File map
- main.tex, references.bib, main.bbl: manuscript and bibliography
- arxiv-submission.tar.gz: main.tex, main.bbl, references.bib, figures/*.pdf
- FACTS.md, VERIFICATION.md: claim and verification notes
- code/: regular_axial.py, axial_dhost.py, verify_transfer.py, make_figures.py
- data/: results.json, verification.json, replay.json, screen_replay.json
- figures/: fig1-3 (PDF and PNG)
