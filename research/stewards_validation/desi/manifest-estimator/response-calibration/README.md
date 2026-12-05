# Can response calibration change the sign of the latitude contrast?

**Yes, in the joint fit to development mock 1.** Holding each fitted linear bias fixed and moving the response parameters from (1.6, 1.6) to (1.66191, 1.53809) makes both fitted amplitudes −40.96684. The original high-minus-low amplitude was −5.11459. The two parameterizations predict the same 72 bandpowers. Independent latitude calibration is a physical input that the proposed contrast analysis needs.

![Amplitude contrast under opposite changes in the tracer response calibration](response-sensitivity.png)

| Weighting of mock 1 | Common p=1.6 | Range over independent p in [1.5,1.7]² | Opposite shift ε needed for zero contrast |
|---|---:|---:|---:|
| Joint synthetic covariance | −5.115 | −13.196 to +3.257 | +0.06191 |
| Cross-region blocks removed | −10.860 | −20.301 to −0.978 | +0.10933 |
| Equal weights | +10.285 | −1.769 to +23.788 | −0.08503 |

The ranges are a sensitivity calculation. They assign no probability to a difference in p between latitudes. Both denominators stay positive and both fitted products are negative across the square, so opposite corners give its exact extrema. The plotted path uses p_low=1.6+ε and p_high=1.6−ε. A shared change to p=1.4 leaves the joint-weighted contrast negative at −5.590.

At fixed linear bias b the modeled spectrum depends on F through the product u=F(b−p). Changing p preserves every predicted bandpower when F is mapped to u/(b−p), for b≠p. The products in the joint fit were −33.82841 and −48.56214. Eight calibration scenarios per weighting reproduce the original objective and all 72 predicted bandpowers with a maximum absolute bandpower difference of 1.46×10⁻¹¹. The reported zero crossings follow directly from equality of the two amplitudes. These are equal-likelihood parameterizations of the development fit. The covariance here is synthetic, and the experiment provides no evidence of a real regional calibration difference.

The product degeneracy is established in quasar clustering. A DESI DR1 quasar analysis used simulations and halo-assembly modeling to construct a tracer-response prior with mean near 1.4. A separate DESI two-point study used a quasar prior centered at 1.6 with width 0.1. Neither establishes the correlation of the latitude-specific responses in this test. The new calculation quantifies the ambiguity on this development mock and its exact window functions. [Assembly-bias calibration study](https://doi.org/10.1088/1475-7516/2026/06/062) · [DESI configuration-space study](https://arxiv.org/abs/2606.24651)

For the blind design, report the fitted response products and their joint uncertainty. Translate them to amplitudes under a separately justified regional calibration model, with explicit cross-region dependence. The signed-in Grok Bot application on the Pro, labeled You Bot (you.md), independently derived the rescaling and identified the need for external response information. Its underlying model was undisclosed. Its extra suggestion about equal signs of the denominators is unnecessary when both signed response calibrations are known.

[Input fit and data lineage](../synthetic-fixture/receipt.json) · [Bandpower check](check.py) · [Numerical results](results.json).

## What happens with published quasar response samples?

The authors released 325 response samples near redshift 1.9 (mean 1.405) and 292 near 2.1 (mean 1.377). Their extended Press–Schechter model bounds p from above at 1.6. The opposite-shift example around 1.6 in the figure puts one region above that bound. The following check stays within the published empirical support for **both** regions. [Original Figure 4 and methods](https://arxiv.org/html/2602.12357v1#S5) · [Released values](https://doi.org/10.5281/zenodo.18469267)

Suppose each region's effective response has the same empirical marginal as the published sample. Hold the fitted mock-1 biases and response products fixed. Entries below give the percentage of draws with a positive high-minus-low amplitude. The range allows every possible dependence between the two regions, while exactly preserving both discrete marginals.

| Redshift sample | Fit | Identical regional p | Independent regional p | All couplings, min to max |
|---|---|---:|---:|---:|
| 1.9 | Joint covariance | 0% | 8.5% | 0–26.2% |
| 2.1 | Joint covariance | 0% | 11.2% | 0–32.9% |
| 1.9 | Cross-region blocks removed | 0% | 2.2% | 0–8.0% |
| 2.1 | Cross-region blocks removed | 0% | 3.1% | 0–11.6% |
| 1.9 | Equal weights | 100% | 87.3% | 69.2–100% |
| 2.1 | Equal weights | 99.7% | 83.2% | 63.7–99.7% |

These percentages describe a sensitivity experiment conditional on the chosen marginal and one fitted development realization. The source's redshifts refer to its weighting schemes. Its simulation samples do not measure the dependence between our latitude regions or the uncertainty on their effective mean responses. Apparent preference for a sign depends both on the assumed joint calibration and the covariance used in the original fit.

All equally weighted couplings form the scaled doubly stochastic polytope. A binary assignment cost represents the strict sign condition, so minimum and maximum are attained by permutations. A separate sorted matching count verified both extrema in all six cases. The archive matched the publisher's checksum. Replay with `python coupling.py data_figures.tar` in the fit-dev environment. [Frozen test](coupling-protocol.md) · [Exact counts, extrema and source hashes](coupling-results.json).

## Direct response-product diagnostic

A second estimator frees the five regional coefficients of the bandpower polynomial and reads out the two coefficients of u. Its fixed equal-weight linear inverse recovers an injected (−35, +50) exactly to 10⁻⁹. On the measured development bands its low/high products are **−830.84 and +89.09**. Enforcing the physical coefficient identities in the same equal-weight fit yields **−32.74 and −35.62**. Relaxing those identities reduces the equal-weight objective from 123.31 to 72.58; the column-normalized design condition number is 8.85.

This discrepancy merits a matched-mock adequacy test before blind use. In the hypothetical Gaussian noise model defined by the 384 independent training vectors, the relaxed product difference is +919.93 with estimated noise SD 301.95. Its single-contrast Student interval is [326.25, 1513.61] under those assumptions. This interval uses the fixed linear estimator and the covariance of its projected independent training vectors. It cannot establish a sky signal or valid coverage on mock 1 itself. Product units here are F(b−p); they differ from primordial-amplitude units. The response products in the transport study above come from the physically constrained fits.

[Fixed estimator and injection check](product_contrast.py) · [Full covariance and synthetic intervals](product-contrast.json).
