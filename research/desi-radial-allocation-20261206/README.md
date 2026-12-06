# A measured draw allocation for DESI radial controls

We tested two ways to spend 64 radial draw vectors on one released DESI
development mock. At the prespecified SGC high-latitude shell,
k = 0.00315959 h/Mpc, the QSO-heavy allocation reduced estimated
Monte Carlo error from **4.91 to 3.90 percentage points** of the native
peak. The two means differed by 0.012 points. Both acceptance criteria
specified before the new seed bank passed.

![Standard-error ratio by shell for the QSO-heavy and balanced allocations](radial-allocation.png)

| Allocation | Counts-minus-FKP mean | Conditional SE | Summed paint time, first run |
| --- | ---: | ---: | ---: |
| 32 QSO, 32 LRG | −222.688 | 4.911 | 87.34 s |
| 56 QSO, 8 LRG | −222.700 | 3.903 | 64.23 s |

The allocation lowered estimated error in the first six shells. In the
three highest shells the estimated errors rose by 0.3%, 12.6%, and 59.3%.
The earlier pilot predicted a 24% reduction at the primary shell. The new
draws measured 20.5%. Use a tracer allocation selected for the shell or the
combined statistic to be estimated. Keep a balanced reference when testing
transfer to other scales.

Paint time covers creating each draw's two arm meshes and Fourier fields.
It uses shared prefixes of the same 88-draw run. It excludes catalogue
intake, baseline work, and the cross-products between draws. A second execution reproduced the
numerical payload exactly and measured 88.58 seconds versus 65.53 seconds
of paint work. The shorter summed paint time measures a narrower stage than complete pipeline runtime.

## Why the allocation changes with scale

For field variance components A for QSO, B for LRG, and C for the
interaction, the crossed mean has variance A/n + B/m + C/(nm).
Subtracting the two allocations' variances shows that 56/8 improves
over 32/32 when A > 7B + 3C/32. The threshold compares variances. When
each tracer costs a different amount to paint, the continuous optimum
with negligible interaction uses n/m = sqrt(A t_LRG / (B t_QSO)).
The two draws in each contrast use common uniforms, while the QSO and
LRG draw streams remain independent. Row-and-column bootstrap estimates
provide an uncertainty sensitivity check. [Crossed-array bootstrap method](https://arxiv.org/abs/0712.1111)

The comparison is conditional on the released sky, masks, weights, and
radial density curves. Independent survey phases and matched random
products are still required for survey covariance and radial-integral-
constraint inference. See the original [DESI cross-power analysis](https://arxiv.org/html/2604.05213v1#S3.SS3).

## Replay and provenance

The first run on the Pro used one CPU rank, 133.66 seconds wall time,
and 2.85 GB peak RSS. Exact replay used 133.97 seconds and 2.97 GB peak RSS.
No RunPod was used. The runner pins the public
mock1 catalogue hashes, the earlier crossed-draw archive, and the
observational DR1 density curves. The standard-library verifier
independently checks all 18 allocation-shell results using differences
over distinct two-by-two cells.

```sh
bash run.sh BIGBOUNCE_REPO CATALOG_DIR MOCK1_LRG_MANIFEST MPI_VENV MPI_LIBRARY_DIR result.json
python reduce.py result.json pilot-summary.json summary.json
python verify.py result.json summary.json
python plot.py summary.json radial-allocation.png
```

[Protocol](protocol.md) · [Reviews](reviews.md) · [Raw results](result.json) · [Summary](summary.json)
