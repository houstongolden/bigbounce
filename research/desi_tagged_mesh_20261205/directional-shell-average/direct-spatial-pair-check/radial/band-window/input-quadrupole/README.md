# Input-quadrupole response with symmetric endpoint sight lines

[Protocol](input-p2-protocol.md) · [Result](input-p2-result.md) ·
[Raw batches](input-p2-profile.json) · [Independent reduction](input-p2-summary.json)

![Output quadrupole responses for monopole and quadrupole inputs](desi-input-p2.png)

At an input endpoint direction (hat n_T), the spherical angular
average of (cos(khat k\cdotmathbf{s})L_2(hat k\cdothat n_T))
is (-j_2(k|mathbf{s}|)L_2(hat s\cdothat n_T)). Average the two
endpoint versions to define the symmetric input response and integrate
the radial kernel against normalized (k^2 dk). The coincident-pair
limit is zero. The input coefficient multiplies (L_2); the factor
of five belongs to the output quadrupole projection only.
[NIST plane-wave expansion](https://dlmf.nist.gov/10.60.E7)

The old monopole-input column and this quadrupole-input column span
a linear response on the selected input bands. A cancellation ratio
uses those same units and this exact line-of-sight prescription.
The complete survey prediction needs the other input bands and
multipoles, the survey's exact line of sight, weights, and physical
wide-angle and integral-constraint contributions.
[Scoccimarro on local estimators](https://arxiv.org/abs/1506.02729) ·
[Beutler, Castorina and Zhang on wide-angle and window coupling](https://arxiv.org/abs/1810.05051)

## Reproduce

Use the environment and frozen public mock listed in the
[parent finite-band archive](../README.md). Put this directory and
its ancestor method directories on `PYTHONPATH`. Prepare
`$BOUND_RECEIPTS` with the ancestor point controls, the
monopole-input `band-profile.json`, and the two new input-P2
point controls. The input-P2 control generator can recreate the latter.

```bash
anchor=../../../../spherical-angle-check/angular96.json
for center in 1 2; do
  "$PYTHON" input_p2_control.py "$VERIFIED_MOCK1" "$anchor" \
    "$center" "$BOUND_RECEIPTS/input-p2-control-$center.json"
done
"$PYTHON" input_p2_profile.py "$VERIFIED_MOCK1" "$anchor" "$BOUND_RECEIPTS" input-p2-profile.json
"$PYTHON" verify_input_p2.py input-p2-profile.json ../band-profile.json
```

[Input sight-line comparison](sightline-comparison/README.md)
holds the output estimator fixed and compares symmetric endpoints,
a physical midpoint and an angular bisector with shared draws.

[Output sight-line comparison](output-sightline-comparison/README.md)
keeps the physical midpoint input fixed and tests four output geometry choices.

[Fixed linear redshift-space template](kaiser-template/README.md)
combines the first three input multipoles in the same released mask.
