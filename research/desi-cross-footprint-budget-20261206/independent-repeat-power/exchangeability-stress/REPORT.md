# An exact paired variance test under exchangeable bank noise

The Gaussian planning calculation assumes bivariate normal repeat means.
A paired sign-flip construction can instead protect the variance-ratio
test under a standardized exchangeable law, even with unequal means and
shared heavy tails. This is a candidate method for future preregistration.
The current work uses synthetic calibration plus an exploratory calculation
on the already released public South tranche. It does not replace the
earlier 32/32 operating decision.

## Exactness and the one-sided null

Write $X=\mu_x+sZ_x$ and $cY=\mu_y+Z_y$ after scaling by the reference
standard deviation and letting $c$ be the SD-ratio ceiling. The latent
paired bank draws are i.i.d. with an exchangeable standardized joint law.
The null is $s\ge1$, with the same latent law across $s$.

Take disjoint successive bank differences in fixed seed order. Squaring
and subtracting gives $W_i=(\Delta cY_i)^2-(\Delta X_i)^2$. Independent
coordinate swaps in these difference pairs preserve the joint law at
$s=1$ and flip the corresponding signs of $W_i$. For
$T=\sum_iW_i$, a subset sign flip changes $T$ by
$-2\sum_{i\in S}W_i$. The upper-tail randomization p-value is therefore
the fraction of subsets with summed weight at most zero. Counting ties
in the tail gives conservative size. Drawing random masks with the
observed identity included gives the finite Monte Carlo version used
below.

At fixed latent banks, each $W_i$ decreases as $s$ increases. Thus the
subset fraction is nondecreasing in $s$. The equality boundary is least
favorable for the composite null in this family. Taking differences
removes the mean nuisance parameters at the cost of half as many
independent weights. Equal variances alone do not imply interchangeability.
Dependence across bank draws or data-dependent pairing would require an
additional invariance argument. For a future conjunction of prescribed
variance gates, requiring each valid component test to pass controls
intersection–union size. That does not supply joint power or validate
the separate timing gate. Codex/Astra independently reviewed the
argument. [Paired interchangeability tests](https://doi.org/10.1080/01621459.1999.10473843) ·
[Exact tests with sampled transformations](https://doi.org/10.1007/s11749-017-0571-1)

## Stress test and power cost

![Synthetic boundary rejection and power by sampling law](test-calibration.png)

The replay uses 4,096 replicates per cell, 511 independent random masks
per replicate, $n=40,120,240$ banks and latent correlation 0.84.
The alternative uses SD ratio 0.89394 against ceiling 1.05. The Gaussian,
shared Student $t_5$ and shared rare-variance models are exchangeable.
A heavier latent challenger innovation deliberately breaks
exchangeability while preserving equal boundary variances.

| Sampling law, 240 banks | Pitman–Morgan false positives | Sign-flip false positives | Sign-flip power |
| --- | ---: | ---: | ---: |
| Gaussian | 5.08% | 4.59% | 93.68% |
| Shared Student $t_5$ | 12.57% | 4.27% | 82.76% |
| Shared rare variance | 12.94% | 4.96% | 84.52% |
| Heavier challenger innovation | 8.40% | 6.57% | 89.60% |

Intervals in the figure are pointwise 95% Wilson intervals for Monte
Carlo error. The nonexchangeable case is a counterexample to treating
equal variances as sufficient. Its reported power accompanies inflated
false positives. In the Gaussian case, the Pitman–Morgan power was
99.80%, showing the price of the disjoint-difference construction.

## Exploratory South readback

The audit fixed adjacent pairs in the published seed order. It evaluated
all $2^{20}$ sign assignments using exact rational arithmetic on the
released prefix means and checked the subset count by two independent
enumerations. The resulting South shell 9 p-value is **0.02301**.
The nine values are available below. This calculation is conditional
on exchangeability, which has not been established for the empirical
bank law. It was computed after the South calibration was released,
uses a one-sided test with a different reference distribution, and
leaves bootstrap coverage and transfer to the held mocks open.

[Simulation](simulation.py) · [All synthetic cells](simulation.json) ·
[Exact South check](south-exact.py) · [South results](south-exact.json) ·
[Figure code](plot.py)
