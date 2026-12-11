# Verification

The 16 finite-wavenumber axial transfer cases were replayed from
`origin/codex/dhost-cubic-exterior-bridge` at commit
`219f8ab74431bd48f064563f0faeb42e515a1984`. A separate fixed-step
integrator directly assembled the traceless Hamiltonian generator in
[FACTS.md](FACTS.md) and evolved the two basis columns. This changes the
perturbation formulation and integrator while sharing the source background
integrator. The independent run reconstructed the longitudinal scale factor
and used the tighter background tolerance of 5e-13.

| Check | Criterion | Observed | Status |
| --- | --- | --- | --- |
| Full transfer receipt replay | Exact bytes of the pinned `regular-transfer-results.json` | 444,493 bytes, SHA-256 `cd3821c7109cd777c8bcb93de84859cd5fb3a1f958545a9bca3fdecb45c37107` | PASS |
| Full principal-screen receipt replay | Exact bytes of the pinned `result.json` | 156,297 bytes, SHA-256 `46e2205cc6a58a1b770a484f2a73b830f1790fb66f219d97ac151f3791182598` | PASS |
| Fixed-step convergence | Refined relative change below 1e-5 and below the preceding change | 4.820e-6 for 1024 to 2048 steps, then 6.852e-7 for 2048 to 4096 steps | PASS |
| Independent generator vs. source replay | Relative difference below 1e-5 across all 16 cases | Maximum 4.901e-7 | PASS |
| Isotropic zero-wavenumber analytic null | Unit diagonal and zero lower-left within 1e-13. Upper-right agrees with separate Simpson quadrature within 1e-5 relative. | Exactly unit diagonal and zero lower-left. Upper-right 1.0013759439202656e-7 vs. quadrature 1.0013759603848212e-7, a relative error of 1.644e-8. | PASS |
| Unit determinant | Independent determinant defect below 1e-12 | Maximum 6.906e-14 | PASS |
| Sampled regularity | Positive C and positive field velocity on the grid, with one sampled sign change of D per branch | 16,385 field points per branch. Minimum C values 3.8414e-8 and 3.8395e-8. Minimum field velocities 0.008459735 and 0.008458697. | PASS |

The table counts the seven scientific checks in `data/verification.json`. The figure files also passed a separate format check. The three single-page PDFs use embedded serif text and have widths of 504, 244.8 and 244.8 pt. Their 300 dpi PNG companions are 2100, 1020 and 1020 pixels wide.

The convergence metric is the maximum absolute element of the change in
the transfer matrix divided by the maximum absolute element of the finer
matrix minus the identity. This measures convergence relative to the
transfer's nontrivial part. The independent vs. replay comparison uses the
source matrix as the denominator reference. The [machine-readable checks](data/verification.json)
include all 16 refinement series. The [compact result ledger](data/results.json)
contains the parameters and headline results.

## Reproduction from the repository root

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/Code/.venvs/bigbounce-papers/bin/python -B papers/axial-constraint-transfer/code/verify_transfer.py
~/Code/.venvs/bigbounce-papers/bin/python -B papers/axial-constraint-transfer/code/make_figures.py
```

Recorded runtime versions are Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1,
and Matplotlib 3.11.2. The Git object for the pinned commit is required
for comparison. The replay bytes, compact ledger, and verification receipt
are generated in `data/`. The figures are generated in `figures/`.
