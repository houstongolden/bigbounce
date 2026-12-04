# Calibrating the fitted-bias rule with unknown common fNL

At a target of 68.27% coverage, the pooled multiplier of 1.158 still undercovered one fresh interstitial truth. For (contrast, common offset) = (30, −50) and (low, high) bias = (2.25, 2.65), it accepted 156/256 draws, 60.9% (95% Wilson interval 54.8–66.7%). The protected multiplier of 2.618 accepted 214/256 there, 83.6% (78.6–87.6%). Across all ten evaluation truths it accepted 83.6–96.1%. All ten point estimates exceeded the target. The price was a larger confidence set: across 42 observations the original, pooled and protected rules accepted 3.93, 4.10 and 6.64 of 13 tested contrasts on average. Respectively 12, 13 and 22 sets hit a grid edge, and 4, 6 and 10 had gaps.

| Contrast | Low bias | High bias | Common offset | Original | Pooled | Protected |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 2.15 | 2.45 | −100 | 168 | 180 | 222 |
| 0 | 2.45 | 2.75 | 100 | 165 | 174 | 229 |
| 120 | 2.45 | 2.75 | −100 | 193 | 198 | 240 |
| 120 | 2.15 | 2.45 | 100 | 171 | 186 | 234 |
| 30 | 2.25 | 2.65 | −50 | 146 | 156 | 214 |
| 90 | 2.35 | 2.55 | 50 | 190 | 200 | 240 |
| 60 | 2.30 | 2.60 | 0 | 172 | 182 | 237 |
| 60 | 2.30 | 2.60 | 300 | 181 | 191 | 242 |
| 240 | 2.30 | 2.60 | 50 | 176 | 193 | 246 |
| 60 | 1.85 | 2.95 | −50 | 176 | 184 | 232 |

Entries are covered draws out of 256 per truth. The receipt gives every marginal 95% Wilson interval and paired decision difference. These intervals are descriptive across the ten cases. The rank-102 tolerance bound yields at least 96.66% simultaneous calibration confidence that coverage reaches 68.27% at the twelve training truths. That guarantee concerns repeated calibration samples at the specified discrete truths, with the fixed Gaussian covariance, tracer model, windows, fitted-cell selection and multistart procedure. Interstitial and outside-grid results are empirical. Coverage between points, with other bias pairs or with actual survey noise remains undetermined.

The fit required 275 optimizer-start retries and completed all trials in 29.6 seconds on four local workers. Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python evaluate.py` in the existing fit-dev environment, then `python verify.py` to independently reconstruct thresholds, coverage counts and grid-size summaries from the stored scores. The protocol was committed before fitting.
