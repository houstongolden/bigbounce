# Output sight-line sensitivity on the released mock

[Protocol](output-p2-sightline-protocol.md) ·
[Result](output-p2-sightline-result.md) ·
[Batch draws and covariance](output-p2-sightline.json)

![Cancellation thresholds for four output sight-line definitions](desi-output-p2-sightline.png)

Here the physical midpoint input quadrupole stays fixed.
The original endpoint contractions use assignment-cell directions.
Each alternative output projection contracts the same assigned
monopole Fourier cross-product against (5 L_2) evaluated using
the physical endpoints, the pair midpoint or the angular bisector.
The symmetric output average combines ordered contractions in their
physical units before applying one fixed peak normalization.
[Pairwise output sight-line estimators](https://arxiv.org/abs/2102.08384)

The same sampled pair contributes to both input multipoles and
all output geometries. The ratio intervals use the estimated
covariance between input-column means. The approximate simultaneous
Fieller set is the set of (q) satisfying

[
(\hat A+q\hat B)^2\le t^2(s_A^2+2q\,\mathrm{Cov}(\hat A,\hat B)+q^2s_B^2).
]

## Reproduce

Use the environment and released mock named in the
[original input quadrupole archive](../README.md). Add the
ancestor method directories and the sibling
`sightline-comparison` directory to `PYTHONPATH`, and
prepare the P0 band result, preceding input sight-line
result and six point controls in `$BOUND_RECEIPTS`.

```bash
anchor=../../../../../spherical-angle-check/angular96.json
"$PYTHON" output_p2_sightline.py "$VERIFIED_MOCK1" "$anchor" "$BOUND_RECEIPTS" output-p2-sightline.json
"$PYTHON" verify_output_p2_sightline.py output-p2-sightline.json
```
