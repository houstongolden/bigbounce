# The cancellation persists across three input sight lines

At the registered output (k=0.01105570,h,\mathrm{Mpc}^{-1}),
changing the input sight line from symmetric endpoints to the
physical midpoint or angular bisector lowers the upper-band
cancellation thresholds by 0.0027 to 0.0036 in (P_2/P_0).
That is about 1.6–1.7% of the symmetric-endpoint threshold.
The threshold is positive for both output orders under all
three conventions. At the lower input band it is negative
under all three conventions.

| Upper-band input sight line | QSO first | LRG first |
| --- | ---: | ---: |
| Symmetric endpoints | 0.173049 | 0.207620 |
| Physical midpoint | 0.170175 | 0.204066 |
| Angular bisector | 0.170326 | 0.204098 |

The maximum upper end of the twelve-cell approximate joint 95%
ratio intervals is 0.208362. With a common positive input ratio
above that value, positive input monopoles, and the two-band model,
both bands have positive contributions in both output orders
for the three tested input definitions. These are conditional
cancellation thresholds, not a measurement of the survey's
input ratio.

The paired midpoint-minus-bisector response coefficients at the
registered upper band are +0.002819 for QSO first and +0.000376
for LRG first, with simultaneous pair Monte Carlo intervals
[0.002572, 0.003067] and [0.000158, 0.000595]. The ratio point
estimates differ by 0.000151 and 0.000032, respectively. The
paired coefficient intervals and the jointly adjusted individual
ratio intervals apply to different quantities.

All 108 output quadrupole sign intervals under pure quadrupole
input exclude zero on the positive side. In the separate family
of 108 sight-line contrasts, 101 intervals exclude zero.
The largest absolute point-estimate contrast is 0.09857 of a
fixed reference peak across the two bands and nine output
bins. Even when signs persist, the sight line changes the
transfer amplitudes. The fresh symmetric endpoint response
differs from the prior independent run by no more than 2.09
combined pair Monte Carlo standard errors across its 36
quadrupole cells.

The comparison used 131,072 shared validation pairs with a
disjoint 8,192-pair pilot. The sampled opening angles reach
126.10 degrees. The kernel was evaluated directly without
expanding in opening angle. One run on the Pro CPU took
161.87 seconds. Independent Codex/Astra reproduced the
registered thresholds and their paired coefficient differences.
Claude Code Sonnet 5.5 confirmed the equal-radius and
interchange checks through first-party OAuth before seeing
the result. The intervals condition on the fixed pilot and
its known control expectations.

This comparison uses only one released development mask at
96³. The two ordered output estimators remain fixed. A test
of output sight lines, a blinded matched mock and the
physical full-survey response remain open.

[Protocol](input-p2-sightline-protocol.md) ·
[Raw batches](input-p2-sightline.json) ·
[Independent summary](input-p2-sightline-summary.json)
