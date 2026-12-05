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
