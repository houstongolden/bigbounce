# North becomes the bottleneck in the South point-estimate scenario

The [earlier planning calculation](../../REPORT.md) needed 615 independent
North–South repeat pairs for the conditional 80% joint-power bound.
Replacing only its nine South inputs with the
[forty-bank empirical South points](REPORT.md) gives **424 pairs** under
the same Gaussian sizing model. North shell 9 then sets the bound.
At the earlier observed 255.76 painting seconds per North–South pair,
the estimate is **30.1 serial painting hours**, compared with 43.7 hours
under the original scenario. South shell 9 alone contributes 182 pairs at
the marginal power used in the joint bound, or 74 at 80% marginal power.

This is a planning sensitivity, with the previous North inputs and all
18 prior thresholds retained. The mathematical bounds and adjacent-integer
checks use the previously verified Gaussian power calculator. The true
pair distribution, finite-sample coverage, and transfer to other mocks
remain open. The serial painting estimate excludes queueing, catalogue
I/O and provisioning.

At the upper descriptive South shell 9 SD-ratio endpoint of 1.05981,
the scenario lies on the non-passing side of the 1.05 ceiling. More paired
banks cannot provide 80% rejection probability there under the planned
level-5% test. The point estimate and this one-coordinate stress show
why a smaller conditional workload cannot by itself justify a commitment
to the full campaign. The prior 32/32 decision governs the reference.

[Scenario calculation](planning-sensitivity.py) · [All 18 rows and stress case](planning-sensitivity.json)
