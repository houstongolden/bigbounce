# A repeat-paint benchmark needs hundreds of independent DESI draws

Under the public-pilot Gaussian scenario, **615 independent North–South repeat pairs** give a conservative 80% joint-power bound for all 18 shell decisions. South shell 9 sets the workload with a projected challenger/reference SD ratio of **0.96006** and a paired-prefix correlation of **0.82720**. Testing only that shell at 80% marginal power would require 247 pairs and would leave the other gates unresolved. The distinct first-shell efficiency gates each require 231 pairs at the marginal power used for the joint bound.

![Grouped bar chart of required repeat pairs by footprint and shell, peaking at 615 pairs for South shell 9](repeat-paint-power.png)

The median observed draw-level painting time was 255.76 seconds per completed North–South pair on the Pro, implying **43.7 serial CPU painting hours** for 615 pairs. Omitting one historical bank at a time gives a workload of **548–760 pairs**, or **38.9–54.0 hours** on the same basis. This sensitivity range is not a confidence interval. The estimate excludes independent catalogue I/O and queueing. Parallel wall time and cloud cost were not measured.

The cost rises sharply near the boundary. At paired-prefix correlation 0.80 and a true ratio of 1.02 against a ceiling of 1.05, that one component requires 6,628 pairs at the marginal power chosen for the 80% joint bound. That corresponds to 471 serial CPU painting hours at the observed rate. At 1.04 against the same ceiling, the count exceeds the 16,384-pair search limit.

The calculation projects variance and covariance from signed crossed moments averaged over seven archived independent paint banks per footprint, all from public EZmock 1. It treats fresh repeat means as Gaussian for power calculations. Their field distribution and cross-mock transfer remain open. The original public-mock reliability experiment stopped on its declared failure and retains 32/32. The shared reference-only estimator remains a candidate to test. No independent mock from the Air's reserve was used.

Codex/Astra independently derived the transformed covariance, the chi-square mixture of noncentral t powers, and the size and power bounds for the conjunction. Direct paired Gaussian simulations matched the numerical calculation on either side of the ceiling and at the boundary. At the boundary, 6,496 of 131,072 simulations rejected, an observed 4.956% against 5%. Comparison at 256 and 512 quadrature nodes checked the adjacent integers around the required counts. [Paired variance test](https://doi.org/10.1093/biomet/31.1-2.13)

A future predeclared audit can first calibrate interval coverage and estimator error on public repeat banks, then estimate whether analogous work on independently held mocks is warranted. Before buying compute, benchmark repeat throughput and establish credible effect sizes per footprint. The 615-pair figure plans a conditional variance certification under one scenario. It does not establish the number of distinct mocks or the number of paints required to score another estimator.

[Protocol](PROTOCOL.md) · [Machine-readable results](result.json) · [Calculation](calculate.py)
