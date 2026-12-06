# A positive quadrupole input can remove the fixed-mask sign reversal

At output (k=0.01105570,h,\mathrm{Mpc}^{-1}), the input P2
column is positive in both input bands and both tracer orders.
For the upper band, it opposes the negative contribution from
the P0-input column and cancels it at input P2/P0 of 0.1730
for QSO first and 0.2076 for LRG first.

| Input band and output order | P0 input | P2 input | P2/P0 at zero output | Approximate joint 95% ratio interval |
| --- | ---: | ---: | ---: | ---: |
| Lower, QSO first | +0.09604 | +2.92620 | −0.03282 | [−0.03317, −0.03247] |
| Lower, LRG first | +0.16002 | +2.18943 | −0.07309 | [−0.07350, −0.07268] |
| Upper, QSO first | −0.54148 | +3.12982 | +0.17301 | [0.17251, 0.17351] |
| Upper, LRG first | −0.49043 | +2.36223 | +0.20761 | [0.20698, 0.20825] |

The lower and upper input bands are [0.00871279, 0.00971279] and
[0.00971279, 0.01071279] (h,\mathrm{Mpc}^{-1}).
Coefficients are divided by the same fixed reference peak in
each output channel. At fixed positive P0 in both bands and
a shared positive input ratio above both upper-band thresholds,
the two bands contribute positively in both output orders.
This is a statement about a two-band diagnostic with a specified
input endpoint convention. The calculation does not infer
the survey's input ratio.

The symmetric input column resolves all 36 output quadrupole
signs across the two bands and nine bins. The point estimate
of the upper-band QSO-first coefficient is 3.21774 using the
QSO input endpoint and 3.04191 using the LRG input endpoint.
The endpoint choice therefore already changes the coefficient
on this mask. These are distinct input conventions. The
ordered output estimator is kept fixed in this comparison.

A Legendre-weighted full-mask forward calculation supplies
the two new point-control means. The direct estimate uses
the analytic angular identity and numerical (k^2) radial
integration. The angular identity agrees with independent
order-131 evaluation to (2.95\times10^{-15}) across the
preflight cases. The 32- versus 96-point radial check agrees
to (1.12\times10^{-16}), and the weighted synthetic repaint
agrees with the pair lookup to (2.34\times10^{-15}).
The ratio intervals invert the approximate simultaneous
four-cell test with the prior P0 and current P2 errors from
independent pair streams. They cover pair Monte Carlo error
conditional on the mask and estimator.

The two point control paints took 197.89 and 194.77 seconds
concurrently on the Pro CPU. The 131,072-pair direct validation
took 198.91 seconds. No paid compute was used. The result
does not include a held-out mask, the anisotropic input mesh
refinement, complete wide-angle terms, or a likelihood fit.

[Protocol](input-p2-protocol.md) · [Ratio analysis](input-p2-analysis.md) · [Raw batches](input-p2-profile.json)
