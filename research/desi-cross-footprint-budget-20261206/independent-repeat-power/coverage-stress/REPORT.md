# The Gaussian DESI allocation test can over-approve under heavy tails

At the 615-repeat planning point and the nominal 5% South shell 9 null boundary, the Gaussian correlation test falsely approved **14.26%** of Student t₅ cases and **13.50%** of cases with a 2% shared high-variance mixture. The studentized covariance statistic gave **5.01%** and **4.97%** in those same cases. An independent-seed replication returned 14.00% and 13.49% for the Gaussian test and 4.76% and 4.88% for studentization. The simulated correlations and marginal SD ratios match the fixed planning inputs across distributions.

![False approval and power of the two DESI gate statistics across four synthetic distributions](test-size-and-power.png)

| Latent law | False approval, Gaussian | False approval, studentized | Power, Gaussian | Power, studentized |
|---|---:|---:|---:|---:|
| Gaussian | 5.25% | 5.27% | 98.92% | 98.92% |
| Student t₅ | 14.26% | 5.01% | 93.25% | 84.16% |
| Shared high-variance draws | 13.50% | 4.97% | 93.59% | 85.02% |
| Skewed dependence | 28.69% | 0.43% | 63.10% | 6.71% |

These are primary-seed results from 32,768 simulations per cell. Power refers to the pilot alternative ratio 0.96006. The Gaussian test's apparently higher power in some cases accompanies higher false-approval rates. The required marginal power for the earlier 80% joint lower bound is **98.89%**, so the heavy-tailed results do not support carrying the 615-pair guarantee over to the studentized test. The skewed synthetic law is a stress case. The observed loss of power in that law makes studentization a comparison arm rather than an adopted correction.

The original Gaussian statistic scales by a denominator that uses the product of marginal second moments. At the zero-covariance boundary its asymptotic null variance instead depends on the second moment of the centered product. For a common variance multiplier W with mean one the inflation factor is E[W²]. That factor is 3 for standardized Student t₅ and 2.3061 for the frozen mixture, implying asymptotic 5%-test false-approval probabilities of 17.11% and 13.94%. For the exponential dependence case the standardized product variance is 29. The finite-sample simulation tests these predictions at feasible sample sizes. The studentized statistic uses the sample variance of the actual centered products and is asymptotically standard normal at zero covariance under iid and finite-moment conditions. [Gaussian paired test](https://doi.org/10.1093/biomet/31.1-2.13) · [Studentized correlation methods](https://doi.org/10.1080/01621459.2016.1202117)

Codex/Astra independently verified the asymptotic argument and the moments of the exponential example. The signed product was also checked via centered squared prefix differences, and every Gaussian simulation matched the exact Gaussian power benchmark within five binomial standard errors. The primary plus replication campaign used 524,288 latent sample sets across law, sample-size and seed combinations, scoring each at three ratios. JSON includes Wilson intervals and paired disagreements. The computation ran locally on the Pro in 8.72 elapsed seconds.

Run both statistics on independently seeded public repeat banks in a predeclared pilot before pricing a certification campaign. Treat observed tail shape, covariance and throughput as planning evidence. Seven development banks per footprint cannot establish the sampling law or validate the quoted power on real DESI output. This study leaves the frozen 32/32 decision and the Air reserve untouched. No compute purchase was made.

[Protocol](PROTOCOL.md) · [Results](result.json) · [Simulation code](stress.py)
