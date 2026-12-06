# Full-catalogue finite-band repaint

[Protocol](dense-band-protocol.md) · [Result](dense-band-result.md) · [Raw result](dense-band-result.json)

![Full-mask forward and direct pair results across two input bands](desi-dense-band.png)

The three boundary receipts preserve all 165 new node evaluations.
The two band midpoints reuse earlier order-17 full-catalogue paints.
This evidence checks two adjacent input bands on the released mock at
96³ and preserves differences from the endpoint-only radial rule.

To replay the arithmetic from this folder in the source checkout:

```bash
python3 verify_dense_band.py . \
  --angular ../../../../spherical-angle-check/angular96.json \
  --midpoint ../../radial-reference-1.json \
  --pair ../band-profile.json --require-crosscheck
```

To regenerate the full boundary paints, use the environment and
public input identities linked from the [finite-band method](../README.md).
Put the original band result and the three radial reference JSON files
in `$BOUND_RECEIPTS` as described in the parent method. Run the three
boundary modes first and then aggregate.

```bash
anchor=../../../../spherical-angle-check/angular96.json
for boundary in 0 1 2; do
  "$PYTHON" dense_band_check.py "$VERIFIED_MOCK1" "$anchor" "$BOUND_RECEIPTS" \
    "$BOUND_RECEIPTS/dense-band-boundary-$boundary.json" --boundary "$boundary"
done
"$PYTHON" dense_band_check.py "$VERIFIED_MOCK1" "$anchor" "$BOUND_RECEIPTS" dense-band-result.json
```
