# Forty fresh South paint banks can calibrate a consequential planning assumption

If the South shell 9 repeat means are bivariate Gaussian, **40 fresh banks** give 80% power to distinguish a correlation of **0.65** from the planning value **0.8272** at a one-sided 5% threshold. At the four-bank pilot's median elapsed time that is **1.34 Pro CPU hours**. Reaching 90% power takes 55 banks and 1.85 hours. These runs measure correlation on one public mock before committing to a North–South variance-ratio campaign.

| True correlation in the sizing scenario | Banks at 80% power | Banks at 90% power | South hours at 80% power |
|---:|---:|---:|---:|
| 0.75 | 148 | 204 | 4.96 |
| 0.65 | 40 | 55 | 1.34 |
| 0.50 | 18 | 24 | 0.60 |
| 0.00 | 7 | 9 | 0.23 |

Heavy tails also affect this smaller calibration. At 64 banks the Gaussian test falsely reports a drop from 0.8272 in **10.39%** of standardized Student t₅ simulations and **9.82%** of simulations with shared high-variance draws. It rejects in **5.06%** of Gaussian null simulations. A Fisher-transform comparison given the true heavy-tail multiplier was conservative in these simulations, with 1.76% and 2.90% false rejections, and its power for 0.65 fell to 56.89% and 67.88%. This comparison uses information unavailable in the real pilot. A 40-bank run is a bounded calibration of the repeat distribution and throughput. A formal claim about the correlation would require a validated sampling model and a predeclared decision rule.

The finite-sample Gaussian calculation averages a conditional noncentral t CDF over the centered predictor's chi-square norm. A second calculation integrates the conditional normal over both chi-square terms. They agree at the selected numerical checks, and the exact Gaussian predictions agreed with every simulated Gaussian rate within five binomial standard errors. The scenario used 32,768 trials per case, with each sample reused under the null and alternative. NumPy/SciPy reproduced the JSON byte for byte on the Pro.

For standardized X and Y, the first-order correlation influence function is XY − ρ(X²+Y²)/2. When the Gaussian pair has a common variance multiplier W with mean one, this quadratic term scales by W. Its variance scales by E[W²]. The delta method then gives asymptotic variance E[W²]/n for Fisher's z. The resulting Gaussian-cutoff null rejection limits are 17.11% under standardized Student t₅ and 13.94% under the shared-variance mixture. Neither simulation supplies these rates for real DESI observations. [Gaussian correlation distribution](https://doi.org/10.1093/biomet/10.4.507) · [Non-Gaussian Fisher-transform asymptotics](https://doi.org/10.1080/00031305.1989.10475666)

No fresh banks or reserved mocks were used in this sizing study. It leaves the 32/32 reference and the prior one-mock stop intact. The elapsed-hour estimates apply to the observed Pro South pipeline only. They include no paid compute, cross-mock generalization, or North measurement.

[Protocol](PROTOCOL.md) · [Results](result.json) · [Calculation](size.py) · [Four-bank public pilot](../public-repeat-pilot/REPORT.md)
