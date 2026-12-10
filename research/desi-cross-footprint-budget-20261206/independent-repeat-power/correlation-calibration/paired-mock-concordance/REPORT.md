# When can disjoint mock pairs detect stable DESI variation?

The eight-mock DESI pilot yields four independent pairs. Even perfect cross-batch sign agreement has a one-sided p-value of **0.0625** under the sign test studied here. Ten mocks provide the first nonrandomized 5% rejection opportunity. At the same 320-bank budget, those ten mocks would have about **5.2% modeled power** at a between-mock log SD of 0.15. This quantifies the cost of using this simple test when paint variance may differ across mocks. It supports using the locked pilot to measure paint noise and characterize variation.

![Minimum p-value by number of mocks and the Gaussian-model power of two bank allocations](concordance.png)

## What makes the test exact

For the frozen North-minus-South log-SD contrast, model the two paint-batch estimates on mock i as its true contrast plus a batch error. Pair the mock slots disjointly before outcomes are available. For each pair, take the difference between the two mock estimates in each batch and check whether the signs agree.

Under a common true contrast, the pair differences are differences of independent centered-symmetric errors. They are symmetric even when the two error laws differ. Their signs are fair conditional on nonzero observations. The two batches are independent under this model, so each pair is concordant with probability 1/2. Disjoint pairs are independent. The conditional null is therefore a binomial count among the non-tied pairs. This controls size under the stated symmetry and independence conditions. It tests for reproducible variations in this contrast across mocks. [Preregistered protocol](PROTOCOL.md) · [Exact binomial sign tests](https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/signtest.htm)

## What the independent banks would cost

Under independent Gaussian mock effects with SD τ and independent Gaussian batch contrasts with variance v, the two pair differences have correlation τ²/(τ² + v). The Gaussian quadrant formula gives a concordance probability of ½ + arcsin(correlation)/π. The model plugs in the previously calculated finite-bank variance at each bank count. The power curves jump when the exact binomial rejection threshold changes. [Gaussian quadrant formula](https://www.cs.cmu.edu/~odonnell/papers/Analysis-of-Boolean-Functions-by-Ryan-ODonnell.pdf#page=332) · [Pinned calibration](calibration.json)

| Mocks | Banks per cap per batch | Total banks | Exact null rejection rate | Modeled power at τ = 0.15 |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 10 | 320 | 0% | 0% |
| 10 | 8 | 320 | 3.125% | 5.21% |
| 10 | 10 | 400 | 3.125% | 5.98% |
| 16 | 10 | 640 | 3.516% | 7.79% |
| 60 | 49 | 11,760 | 4.937% | 80.12% |

The last row minimizes bank count among 4–1,024 disjoint pairs and 5–80 banks per cap per batch in this working model. Using exact integer binomial thresholds and independent quadrature for the paint variance reproduced the minimum across 3,973 designs costing at most 11,760 banks. The released development timings imply **about 502 serial rank-hours** at that minimum. This extrapolation excludes staging, retries, baselines, reduction and changes in per-bank cost across mocks. It gives no assurance that the needed approved independent realizations are available. [Independent optimum check](verification.json) · [Development timing receipt](development-paint-timing.json)

## Stress tests and limits

For sixteen mocks with ten banks per cap per batch, 30,000 trials per cell produced a **3.48%** rejection rate with heterogeneous Gaussian-draw finite-bank noise and **3.44%** with unequal-scale symmetric t5 contrast errors. The exact null target is 3.516%. An intentionally asymmetric mean-zero example gave **82.83%** rejection at the same null true contrast. Centering alone offers no protection when paired difference signs are biased.

For the selected projected design, full finite-bank Gaussian simulations gave **80.39%** power with a pointwise Wilson interval of **79.94–80.84%** for the Monte Carlo estimate. This checks the Gaussian-contrast approximation under a related synthetic model. The released mock cannot establish symmetry, independence, or performance on the upcoming blinded sample. [Exact and simulated results](result.json) · [Independent review and stress-test correction](STRESS_NOTE.md)

No fresh catalogue or reserve input was accessed. The original 320-bank layout and 32/32 operating decision remain the basis of the pending pilot. Empirical assessment of cross-mock variation requires the approved roster and independently painted batches.

## Replay

This local CPU run used NumPy 2.5.5, SciPy 1.18.1, Matplotlib 3.11.2 and Python 3.14. The numerical results replayed byte for byte. An independent Codex analysis checked the proof and the two-dimensional Bartlett simulation. Its feedback prompted the added unequal-variance finite-bank case.

```sh
shasum -a 256 -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 python -B analyze.py > replay.json
cmp result.json replay.json
OPENBLAS_NUM_THREADS=1 python -B verify.py
python -B plot.py
```
