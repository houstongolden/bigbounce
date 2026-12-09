# Exploratory North–South contrast on public EZmock 1

After the frozen North tranche was complete, the signed-in Grok Bot science
reviewer independently identified the need for a direct contrast. Its
approximation from the two published marginal intervals used a conditional
independence assumption. The serving model was not disclosed.

The Python replay here uses the two hash-pinned reductions directly. Within
each cap it resamples complete challenger/reference bank pairs, drawing
independent cap-level bootstrap index arrays with PCG64 seed 2026121342. The
estimand is the North/South ratio of the two shell 9 SD ratios. The estimate is
**1.12979**, and the 95% percentile interval from 65,536 draws is
**[0.88985, 1.42134]**. This is an exploratory conditional interval under
independent paint draws, with unverified coverage. It includes equality.
The experiment conditions on the same underlying EZmock realization. A
difference or transfer across independent realizations cannot be established
from these two caps. The 32/32 decision stands.

Reproduce from this directory with NumPy.

```sh
python3 -B cap_contrast.py reduction.json ../public-tranche/public-tranche-reduction.json
```

The [machine-readable result](cap-contrast.json) records the exact numbers.
