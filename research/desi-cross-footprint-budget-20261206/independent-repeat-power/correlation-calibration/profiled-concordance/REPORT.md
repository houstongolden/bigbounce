# How much can the eight-mock DESI pilot learn about stable cross-mock variation?

A sign test that profiles over the unknown common contrast can reject at 5% with eight mocks. At the reference effect, it rejected in only **2 of 20,000** simulated finite-bank pilots. An exact Kendall rank test detected **7.73%** under the corresponding exchangeable model. In a separate unequal-noise experiment with sixteen mocks, Kendall’s null rejection rose from its exact **4.80%** calibration to **5.51%**. The methods trade robustness against sensitivity. The frozen 320-bank pilot is still best used to measure within-mock noise and describe cross-mock variation.

![Simulated power by mock count and bank allocation for profiled concordance and Kendall ranks](profiled-concordance.png)

## An exact bound with unequal symmetric errors

Write Xᵢ and Yᵢ for independent North-minus-South log-SD contrasts from the two batches for mock i. If all mocks share true contrast μ and errors are independent, continuous and symmetric about zero, each fixed-μ sign agreement has probability ½. The laws and variances may vary by mock and batch. At a specified μ, the agreement count has the binomial null law. The maximum of the one-sided p-value over all μ includes the true null μ, so the resulting p-value remains valid. Counting zeros as disagreement makes the fixed-μ calculation conservative for symmetric ties.

At any μ, disagreement corresponds to the closed interval between Xᵢ and Yᵢ covering μ. Profiling therefore requires the largest overlap among these intervals. At eight mocks, the test rejects only if all eight intervals are disjoint, giving at least seven agreements at every candidate center. The fixed-center bound at this cutoff is **9/256**. With identical independent continuous null draws, the rejection probability is exactly **1/2,027,025**. All pairings of the ordered endpoints are then equally likely, and the only disjoint arrangement pairs consecutive endpoints. This explains the conservatism in the finite-bank simulations. The earlier disjoint-mock test had four pair signs and a minimum one-sided p-value of 1/16. [Earlier disjoint-mock analysis](https://github.com/houstongolden/bigbounce/pull/38) · [Protocol](PROTOCOL.md)

## What exchangeability buys

If the two batches are independent and each batch is exchangeable across mocks under the null, their relative rank order is uniform in the absence of ties. An exact one-sided Kendall test uses the lower tail of the inversion count. At eight mocks, six or fewer inversions reject at **3.05%**. Exhaustive enumeration of all 40,320 permutations agreed with the recurrence used in the simulation. The rank test requires exchangeability across mocks. A common true contrast by itself does not supply that property. [Kendall rank tests](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kendalltau.html) · [Independent numerical verification](verification.json)

| Finite-bank simulation | Profiled sign rejection | Kendall rejection |
| --- | ---: | ---: |
| Eight mocks, common noise, zero between-mock SD | 0 of 20,000 | 3.05% |
| Eight mocks, common noise, between-mock log SD 0.15 | 0.01% | 7.73% |
| Sixteen mocks, common noise, zero between-mock SD | 0.01% | 4.82% |
| Sixteen mocks, unequal North noise, zero between-mock SD | 0.005% | 5.51% |

The Kendall result in the last row has a pointwise Monte Carlo interval of **5.20–5.83%**, compared with the 4.80% exact common-noise calibration. The stress case held South at the released correlation and split North between 0.60 and 0.95. The experiment checks one form of heterogeneity, so it does not quantify the effect of all possible noise laws. [All simulation cells](result.json)

## Planning implication

At between-mock log SD 0.15, the lowest tested Gaussian planning cost reaching 80% for Kendall was **5,120 banks**, achieved by both 16 mocks with 80 banks per cap per batch and 32 mocks with 40. The profiled sign method first crossed 80% at **20,480 banks**, with 64 mocks and 80 banks per cap per batch. These are discrete grid results under the released mock-1 calibration. They do not replace the earlier disjoint-pair planning grid, and they do not demonstrate a real DESI operating rate or authorize compute. The synthetic experiment leaves the locked layout, custody requirement and 32/32 operating decision in place. [Calibration input](calibration.json) · [Independent model review](REVIEW.md)

## Replay

On the Pro, Python 3.14 with NumPy 2.5.5 and SciPy 1.18.1 reproduced the JSON byte for byte. The figure uses Matplotlib 3.11.2. No candidate catalogue or reserve was opened.

```sh
shasum -a 256 -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 python -B analyze.py > replay.json
cmp result.json replay.json
python -B verify.py
python -B plot.py
```

## Sharper null calibration

The follow-up [proves a sharp heterogeneous-null calibration](SHARP_CALIBRATION.md) and replays the same simulation grid. The eight-mock rejection region and the grid minimum at the reference effect stay the same.
