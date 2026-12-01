# Reproducibility manifest -- P1B / namaster-proof (directive Q2)

## 1. External data sources and libraries

| Source | Use | Link |
|---|---|---|
| NaMaster / PyMaster (2.6 in the retained production artifact; 3.0 in the spin-0 cross-check) | workspace tensor, reference estimator (optional for install) | https://github.com/LSSTDESC/NaMaster |
| healpy | map and mask handling in the integration example | https://healpy.readthedocs.io |
| CAMB 1.6.6 | raw EE/BB spectra for the production campaign | https://camb.info |
| numpy >= 1.24 | only hard install requirement of the package | https://numpy.org |

No proprietary data and no authenticated API. APIs used: none.

## 2. Scripts and artifacts

| Item | Path | Compute | Cost | Wall-clock |
|---|---|---|---|---|
| Package and unit tests | `packages/namaster-proof/` (tests: `tests/`; 41 tests, 39 run and 2 skipped standalone, per the manuscript) | local CPU | $0 | seconds |
| PyMaster integration example (Nside=16) | `packages/namaster-proof/examples/pymaster_integration.py` | local CPU | $0 | a few seconds |
| Workspace regeneration check | `packages/namaster-proof/examples/rebuild_workspace_check.py` | local CPU | $0 | see manuscript Availability section |
| 500-realization physical campaign (Nside=512, lmax=1024, 3 injected angles) | `reproducibility/p1_namaster_500mc/` (results in `results/physical_spectrum_v2/`) | commodity multi-core CPU, 8 workers | about $0 | about 700 s (several hours single-worker); environment-dependent |
| Blind-test batches 1 to 4 | `pipelines/namaster_proof/blind_test/` (`run_blind*.py`, `RULES_v2..v4_FROZEN.md`, sealed/ and public/ directories) | CPU only | $0 | batch 1 about 1 to 2 min; batch 2 about 11 s core; batch 3 under 2 min; batch 4 not separately timed in the manuscript |
| PyMaster cross-check | `pipelines/namaster_proof/blind_test/pymaster_crosscheck.py`; manifest `reproducibility/manifests/experiments/p1b-pymaster-crosscheck-2026-09-05.json` | local CPU, throwaway PyMaster 3.0 venv | $0 | seconds |

Reproduce committed blind-test runs with the committed `key.txt` / `assignment.json` in the `sealed*/` directories; do not rerun the seal scripts (they draw a fresh random key).

## 3. Reproduction cost summary

Everything above runs on CPU. Total reproduction cost about $0; the only multi-hour item is the 500-realization campaign if run single-worker.

## 4. Not verified by this kit

The kit builder did not install numpy/PyMaster, so tests and examples were NOT re-executed on 2026-11-30. Run `python -m pip install ./packages/namaster-proof pytest && pytest packages/namaster-proof/tests` (CHECKLIST step 3) and record the result before publishing.
