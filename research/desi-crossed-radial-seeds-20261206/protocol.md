# Crossed radial draws on the released DESI SGC high-latitude mock

Use only public dark v1 FFA mock 1, random index 0, and the pinned SGC
observational DR1 v1.5 density inputs. Freeze the 96³ lattice, native alpha,
per-row weights, angular coordinates and nine bin definitions from the
external radial experiment. This is a follow-up at its previously identified
most sensitive SGC high shell, k=0.00315959 h/Mpc. Keep all nine shells visible.

Reproduce the original eight diagonal seed pairs within numerical tolerance and extend to sixteen with the original independent QSO
and LRG seed streams. Use common uniform variates across the observed
counts and FKP arms for each tracer. Evaluate each of the 16 QSO field
perturbations against each of the 16 LRG perturbations. Verify the native
spectrum, exact baseline weights, all of the first eight diagonal values, bilinear
closure and equality of the crossed mean to the product of mean fields.
Check direct closure for all pairings. Require residuals below 1e-9 of the regional native peak.

Report total, QSO-only, LRG-only and interaction contrasts. Compare paired
diagonal estimates with the full crossed mean. Use independent resampling of
the sixteen QSO and sixteen LRG indices, with replacement and 4,096 fixed-seed
replicates, to estimate conditional radial Monte Carlo uncertainty. Also
report disjoint 8-by-8 block estimates. For each shell, show the QSO, LRG and
interaction contributions to the finite-draw variability using the row,
column and residual mean squares of the balanced crossed array. Report any
negative finite-sample component as an unresolved estimate and retain its
signed value.

The 256 field pairings reuse the same 32 field draws. Uncertainty concerns
radial assignment on one fixed mock. Independent survey phases, matched
random products, and the survey joint likelihood covariance remain separate
requirements. The Air held-out assignments are outside this experiment.

Treat the crossed variance-component estimate as the primary uncertainty
diagnostic. The row-and-column bootstrap can overestimate variance from
the pure interaction, so report its intervals as sensitivity diagnostics.
