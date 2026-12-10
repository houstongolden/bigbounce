# Sharp null calibration for the DESI paired-interval statistic

Keep the original shell-9 contrast and the paired interval statistic W, the maximum overlap among the closed intervals joining the two batches for each mock. Under a common true contrast, require independent, continuous errors symmetric about zero. Error laws may differ between observations. Neither the calibration nor its verification opens a mock catalogue.

## Exact finite-sample result

Center the observations at the unknown common contrast for the proof only. Condition on all 2n absolute error magnitudes. The observation signs are then independent and fair. Let C_i indicate that the two signs in pair i differ and let K be the number of crossing intervals. Every crossing interval contains the center, so W is at least K.

Let J be the pair containing the smallest absolute error. If this pair does not cross, its near endpoint lies inside every crossing interval. The endpoint itself is in pair J's closed interval. Thus W is at least K + (1 − C_J) = 1 + sum_{i ≠ J} C_i. Conditional on the magnitudes the sum has the Binomial(n − 1, 1/2) law.

The bound is attained by giving each pair an independent continuous magnitude distribution supported in its own band, with all bands positive, disjoint and strictly ordered. Apply independent fair signs. Noncrossing intervals are disjoint. If the innermost pair crosses, its interval lies inside every other crossing interval and intersects no noncrossing interval. The maximum depth is then K. If the innermost pair does not cross, the depth is K + 1. This gives the least-favorable lower-tail probability

`sup P(W ≤ d) = P(Binomial(n − 1, 1/2) ≤ d − 1)`

for each integer d, with probability zero at d = 0 and one at d ≥ n. The center is not estimated by this rule. Symmetry and independence are substantive assumptions, including independence between the two batches under the null. The separated-band construction proves sharpness over heterogeneous noise laws. The smaller IID-endpoint probability from the original analysis still applies in that special case.

## Verification design

Enumerate all pairings and sign assignments for one through four mocks, check the pointwise bound, and require a separated-band pairing to attain every lower-tail bound. Compute exact 5% thresholds with rational arithmetic. Reuse every seed and simulation cell from the original protocol, changing only the interval-overlap cutoff. Verify unchanged Kendall counts and unchanged sign-test counts wherever the cutoff agrees. The simulated operating characteristics describe the original models and preserve the blinded pilot allocation.

## Results and implications

| Mocks | Previous 5% overlap cutoff | Sharp 5% overlap cutoff |
| ---: | ---: | ---: |
| 8 | 1 | 1 |
| 9 | 1 | 2 |
| 10 | 1 | 2 |
| 16 | 4 | 4 |
| 32 | 10 | 11 |
| 64 | 24 | 25 |

The eight-mock worst-case size is **1/128**. Its 5% rejection region is unchanged, and it still rejected only **2 of 20,000** at the reference finite-bank alternative. Nine mocks can now use depth 2 at size **9/256** under the stated null. This is an exact calibration result. The original simulation grid did not evaluate nine or ten mocks.

At 32 mocks and ten banks per cap per batch, the finite-bank reference alternative rose from **0.23%** to **1.11%** rejection. At 64 mocks and 80 banks, the Gaussian reference alternative rose from **96.88%** to **98.38%**. The lowest tested design reaching 80% for the sign test still used **20,480 banks**. The replay changes no current sampling or 32/32 operating decision. A separate Codex reviewer checked the argument, edge cases and equality construction.

### Holding the total at 320 banks

The [fixed-budget comparison](FIXED_BUDGET_PROTOCOL.md) allocated the same 320 banks across eight, nine, or ten synthetic mocks. At the reference between-mock log SD of 0.15, the sharp test rejected **0, 69, and 9 times out of 100,000**. Nine mocks yielded the highest rejection rate at **0.069%** (pointwise Wilson interval **0.055–0.087%**). At log SD 0.30, rejection was **0.002%, 0.578%, and 0.123%**, respectively. Under the simulated common-center null, rejection was **0%, 0.022%, and 0.002%**. Compare these model-specific frequencies with the exact least-favorable bounds above. The test remains too weak in these configurations to serve as a confirmatory gate for this pilot. [All numerical results](fixed-budget.json)

```sh
OPENBLAS_NUM_THREADS=1 python -B sharp_calibration.py > sharp-replay.json
cmp sharp-calibration.json sharp-replay.json
OPENBLAS_NUM_THREADS=1 python -B fixed_budget.py > fixed-budget-replay.json
cmp fixed-budget.json fixed-budget-replay.json
```
