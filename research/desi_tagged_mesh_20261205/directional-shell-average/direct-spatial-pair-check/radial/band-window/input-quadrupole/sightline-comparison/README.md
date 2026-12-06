# Comparing three input sight-line prescriptions

[Protocol](input-p2-sightline-protocol.md) ·
[Result](input-p2-sightline-result.md) ·
[Batch records and covariance](input-p2-sightline.json)

![Cancellation thresholds for three input line-of-sight definitions](desi-p2-sightline.png)

This test changes the input quadrupole kernel only. The output
estimator, channel normalization, two input bands and nine output
bins stay fixed. The comparison uses the same pairs across the
three prescriptions, with disjoint-pilot control coefficients
and deterministic common reference means. Conditional on a fixed
pilot, the expected control correction is zero for every target.
The covariance from the validation batches retains the correlation
between the absolute responses and paired differences.

At equal nonzero endpoint radii and a nondegenerate opening angle
(	heta), the midpoint and angular bisector coincide and both
give (L_2=-1/2) against the separation. The symmetric endpoint
average gives ((3\sin^2(	heta/2)-1)/2). This is a useful exact
test of the geometry. At coincidence the spherical (j_2) factor
is zero before a sight-line ambiguity can affect the pair.
See the geometric definitions and separate treatment of output
estimators in [Philcox and Slepian](https://arxiv.org/abs/2102.08384)
and [Slepian and Eisenstein](https://arxiv.org/abs/1510.04809).

## Reproduce

Use the environment from the [input quadrupole archive](../README.md).
Put the required ancestor modules on `PYTHONPATH`, and point
`$BOUND_RECEIPTS` at the digested P0 band result, preceding symmetric
input-P2 result and six archived point-control files. Run from this
directory.

```bash
anchor=../../../../../spherical-angle-check/angular96.json
"$PYTHON" input_p2_sightline.py "$VERIFIED_MOCK1" "$anchor" "$BOUND_RECEIPTS" input-p2-sightline.json
"$PYTHON" verify_input_p2_sightline.py input-p2-sightline.json ../../band-profile.json ../input-p2-profile.json
```
