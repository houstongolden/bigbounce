# BigBounce · two manuscripts for scientific review

**December 12, 2026 · Drafts only.** Open the two PDFs in the papers folder. Each has a corresponding source archive and draft title, author and abstract. Keep this package separate from any submission. The manuscripts are frozen at [70e929bb](https://github.com/houstongolden/bigbounce/tree/70e929bb270c1d381cffb09f9f0bae346648eb75/research/stewards_validation/manuscript-replay).

## Questions for a referee

1. **Axial, Section II.D and Table I.** Does the expansion measurement really restore the missing momentum at the crossing? Check whether the synchronized elapsed-time, kinetic and field clocks compare physically defensible endpoints. Appendix A gives the small-shear limit. The clock roots use a separately calibrated seed from the baseline transfer matrices. The mixed-model transverse instability limits the interpretation.
2. **Cubic, Section V.D and Figures 4–5.** Is the reset a useful preparation? Can matching the same two incoming measurements constrain a unique exit? At equal background expansion the phase fractions are 15.05% and 83.19% on separate branches. Check the pole in the expansion clock and the regular late zero separately. The two angles for spatial position and initial data serve different purposes.
3. **Both.** Identify the closest prior derivation, any dependence on the selected background or gauge, and what could falsify the result. Specify which claims to narrow or remove. These are model calculations with shared inputs. Neither manuscript establishes an observational detection or the viability of the cosmology.

## Offline checks

Use a fresh extraction for each run. No credentials, remote repositories, services, GPU or network are used by the checks. Install the dependencies separately. From the extracted review directory run

    bash review_typeset.sh
    bash review_baseline.sh
    bash review_replay.sh
    bash review_shear.sh
    bash review_contrast.sh
    bash review_histories.sh

The first command requires pdfLaTeX, BibTeX, REVTeX 4.2 and the packages declared in main.tex. It rebuilds both papers in separate directories, checks logs and compares the bibliographies and PDF bytes. The reference compiler was pdfTeX 1.40.29 in TeX Live 2026.

The second command regenerates the two axial baseline receipts and the cubic transport receipt. The third verifies SHA256SUMS and runs the selected extension tests. The fourth runs the new calibration and small-shear checks for Appendix A. The fifth tests Section V.B on two grids with two solvers. It compares the seventh-order difference against the recorded output and checks the sign under each specified physical matching rule. It does not bound either individual ratio at finite amplitude. The sixth command reproduces the individual histories in Section V.B and checks the interpolation inequality on freshly computed coefficients. The preceding contrast test uses separate pairwise constraints. The computational checks collectively require Bash, Python 3.12 with NumPy 2.5.5, SciPy 1.18.1 and SymPy 1.14.0, C++17, pkg-config, GMP and MPFR. Keep assertions enabled. Review any differences in run/ before inferring a scientific discrepancy. Exact text and PDF hashes can depend on library, compiler, font and platform versions.

| Test | What to inspect |
|---|---|
| axial/expansion_readout.py | Symbolic trace and momentum response from the metric. |
| axial/guard.cpp | Interval bounds on the absolute determinant for the isotropic and shear cases. |
| axial/mpfr_check.cpp | Three ordered roots for each of the mixed and cubic polynomials. Clocks 0, 1 and 2 denote elapsed, kinetic and field. |
| cubic/action_constraints.py and area_clock.py | Four scalar variations, negative control, carried and compensated histories. |
| cubic/clock_phase.py and clock_wavelength.py | Two solvers, seven withheld angles, sign windows and nine wavenumbers. |
| cubic/clock_fold.py | Imports clock_epoch.py and epoch_check.py. Checks the two expansion branches and nonlinear sampling of truncated fields. |

The kit contains selected computational tests. It does not rerun every supplementary calculation or regenerate every figure. The axial baseline is from [7a283bbc](https://github.com/houstongolden/bigbounce/tree/7a283bbc921a310ec049198cfea70a91931e6537/papers/axial-constraint-transfer). Use the supplied replay commands. The upstream verification programs assume a Git checkout or write to the original data paths. The cubic code/data snapshot comes from [190a1352](https://github.com/houstongolden/bigbounce/tree/190a13522684c3ae56db82bf087698e926ee631a/papers/cubic-boundary-response). The axial guard source combines the interval engine with the expansion bound. See the linked research records in the manuscripts for other inputs. A successful local replay cannot substitute for external replication, review of the physical premises or author signoff.
