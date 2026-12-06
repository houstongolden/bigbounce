# The output sight line shifts the cancellation without changing its sign

At the registered output (k=0.01105570,h,\mathrm{Mpc}^{-1}),
all four tested output projections preserve positive monopole
leakage in the lower band and negative monopole leakage in the
upper band. The output response to midpoint-quadrupole input
is positive in both bands and all four output geometries.

| Output sight line | Lower-band cancellation ratio | Upper-band cancellation ratio |
| --- | ---: | ---: |
| Assignment-cell endpoint average | −0.052443 | +0.187303 |
| Physical endpoint average | −0.056870 | +0.182897 |
| Physical midpoint | −0.091452 | +0.190959 |
| Angular bisector | −0.094022 | +0.195549 |

The full upper-band point-estimate span is 0.012652 in input
(P_2/P_0). It is larger than the approximately 0.003 shift
in the earlier input-only test. The two tests hold different
pieces of the estimator fixed, so these are observed differences
between the two controlled exercises. The upper-band bisector
threshold has approximate simultaneous 95% Fieller interval
[0.194876, 0.196221], retaining the covariance between the two
input-column estimates. The lower band stays positive for
nonnegative input (P_2/P_0) in this model.

Moving the output contraction from assignment cells to physical
endpoints lowers both cancellation ratios. Moving from physical
endpoints to the midpoint lowers the lower-band ratio and raises
the upper-band ratio. The bisector continues those two shifts.
The lower-band monopole leakage illustrates the size of this
effect. It rises from +0.153 for symmetric assignment-cell
endpoints to +0.265 for the midpoint, in units of the fixed
QSO-first reference peak. Thirty-five of the 36 consecutive
paired changes have intervals excluding zero. The unresolved
cell is the lower-band quadrupole input at output (k=0.00908094)
for bisector minus midpoint.

The prior two ordered spectra were first converted to a common
peak normalization and averaged in physical units. That baseline
agrees with the fresh shared-pair baseline within 1.65 combined
Monte Carlo standard errors across the 12 compared coefficients.
Direct sparse Fourier sums agree with all four new computations
on the synthetic catalogues within (1.0\times10^{-15}) absolute.
Codex/Astra independently reproduced the registered thresholds
and signs from the common batches.

The local Pro CPU run took 63.16 seconds with 131,072 validation
pairs and a disjoint 8,192-pair pilot. These results characterize
one released mask, two narrow input bands, and three output bins.
The actual physical input multipoles, survey geometry, blinded
mock transfer, and complete survey window remain open.

[Protocol](output-p2-sightline-protocol.md) · [Raw batches](output-p2-sightline.json) · [Independent reduction](output-p2-sightline-summary.json)
