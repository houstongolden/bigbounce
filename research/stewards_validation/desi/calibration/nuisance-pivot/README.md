# How much of the regional amplitude contrast can a nuisance-independent test rule out?

Even with 401 independent Gaussian covariance-training draws, the test retained 61–62% of the contrast grid at the two interior-bias truths. All four interior-bias scenarios exceeded the preregistered 50% width criterion. This rules out using this construction as the default for the proposed blind analysis under the stated decision rule.

| Independent training draws | Regional amplitudes | Low, high bias | Mean grid retained | True contrast included | Entire grid included |
|---:|---|---|---:|---:|---:|
| 16 | 0, 0 | 2.3, 2.6 | 73.6% | 128/128 | 42/128 |
| 16 | −50, +50 | 2.3, 2.6 | 68.8% | 128/128 | 26/128 |
| 16 | −50, +50 | 1.6, 2.6 | 78.8% | 127/128 | 46/128 |
| 401 | 0, 0 | 2.3, 2.6 | 62.2% | 127/128 | 17/128 |
| 401 | −50, +50 | 2.3, 2.6 | 60.6% | 126/128 | 13/128 |
| 401 | −50, +50 | 1.6, 2.6 | 67.3% | 127/128 | 7/128 |

For amplitude divided by 100, denoted by x, and response v=x(b−p), three affine restrictions on the five regional coefficients have zero expected residual at the true amplitude. The residual has sampling noise even at b=p, where the amplitude drops out of the physical mean. For a fixed full-rank projection, independent Gaussian noise and sample-centered covariance estimated from n independent draws, the regional quadratic statistic has distribution 3(n−1)/(n−3) times F(3,n−3). Testing each region at 2.5% gives at least 95% inclusion of the true difference by a union bound, provided the true regional amplitudes are tested. All disconnected and empty sets count. The table uses the finite grid in the protocol. The Gaussian covariance and fixed response assumptions require separate checks in survey applications.

An independent raw-matrix check with 16,384 draws retained the true regional null 97.62% of the time at n=16. Substituting a chi-square cutoff retained only 91.56%. The related principle of inverting a test on an unknown ratio has a classical precedent in [Fieller (1954)](https://academic.oup.com/jrsssb/article/16/2/175/7026708).

The [frozen protocol](protocol.md), [simulation](evaluate.py), [cell results](results.json) and [scale verification](verify_scale.py) specify the replay. The [physical confidence-set comparison](../physical-confidence-set/) separately enforces the nonlinear bias relation.
