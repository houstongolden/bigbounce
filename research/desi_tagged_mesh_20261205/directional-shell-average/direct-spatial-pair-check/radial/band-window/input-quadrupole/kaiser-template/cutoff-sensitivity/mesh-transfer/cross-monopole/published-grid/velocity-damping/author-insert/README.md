# Author-review insert and fixed-covariance likelihood projection

The [two-page insert](note.pdf) derives a first-order likelihood test and gives
the published-grid velocity-damping result. The table is generated from the
parent [paired batches](../velocity-damping.json) and checks the archived SHA-256.
The note and implementation cover the fixed-covariance, locally linear case.
The actual constrained fit and independent mock covariance remain required.

Run `python3 build_table.py` and compile `note.tex` twice from this directory.
Run `python verify_profile_bias.py` with NumPy and SciPy installed to reproduce
the synthetic checks. The 96 covariance fixtures compare the projection with
a simultaneous generalized least-squares fit, test shared-noise differences,
recover 288 exact synthetic injections, and check ordering and nuisance units.
A bounded two-observable control reverses the sign of the unconstrained
shift when the nuisance solution reaches its physical lower bound.

Codex/Astra derived the profiling formula and specified its identifiability
and blinded-fit checks. Claude Code Sonnet 5.5 independently reviewed the
sign, nuisance projection and inference boundary on Pro using first-party
OAuth. The insert incorporates its findings on retained information,
active constraints, the choice of model and covariance, and paired refits.

[Likelihood intake](intake/README.md) documents release availability and validates the fitted axes and covariance treatment.
