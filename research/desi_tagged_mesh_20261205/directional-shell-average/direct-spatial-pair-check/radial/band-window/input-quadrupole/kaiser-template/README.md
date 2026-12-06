# A fixed linear redshift-space template through the mock window

[Protocol](kaiser-protocol.md) · [Result](kaiser-result.md) ·
[Raw shared batches](kaiser-window.json) ·
[Template inputs](kaiser-template.json)

![Model multipole contributions to the DESI window response](desi-kaiser-window.png)

The input is a linear cross-Kaiser model at the published LRG×QSO
FKP effective redshift. The input spectrum is
((b_Q+f\mu^2)(b_L+f\mu^2)P_m(k)), with the published
redshift-bias coefficients and no fitted bias offsets. The growth
rate and linear matter spectrum come from the pinned CLASS run.
The template supplies a fixed physical test rather than a fit to
the development mock.
[Linear redshift-space distortions](https://academic.oup.com/mnras/article/227/1/1/1065830) ·
[DESI cross-tracer redshift and bias calibration](https://arxiv.org/abs/2604.05213) ·
[CLASS](https://arxiv.org/abs/1104.2933)

The code expands the angular polynomial in (L_0,L_2,L_4), then
uses the orientation kernels (j_0,-j_2L_2,+j_4L_4) with the
midpoint input direction. It computes the response per unit
(int k^2P_m(k)dk) in each input band. The nine tiled coarse
bands combine with their masses for a truncated broadband
calculation. Relative amplitudes are anchored to the input
monopole coefficient and a common fixed output peak. Multipole
covariance enters because the prediction sums contributions
within each batch before estimating uncertainty.

## Reproduce

Use the [output LOS archive](../output-sightline-comparison/README.md) and its parent
environment and pinned catalogue. Put this directory and the
ancestor method directories on `PYTHONPATH`. Include the
sibling input and output sight-line method folders. The
[Pro launcher](run-kaiser-window.sh) records exact lane-local dependencies. The
stored CLASS parameter file and template retain the input
spectrum hash, source revision, compiled binary hash,
units and bias coefficients. The gzip member preserves
the original CLASS spectrum bytes. Regenerate the background
table with the archived parameter file to independently
rebuild the fixed template.

```bash
anchor=../../../../../spherical-angle-check/angular96.json
"$PYTHON" kaiser_window.py "$VERIFIED_MOCK1" "$anchor" "$BOUND_RECEIPTS" kaiser-window.json
"$PYTHON" verify_kaiser_window.py kaiser-window.json kaiser-template.json
```

The directory of bound receipts must include the new
`kaiser-template.json` and the existing six isotropic
and quadrupolar deterministic point-control receipts
used by the output sight-line study.

[Input cutoff sensitivity](cutoff-sensitivity/README.md) follows the
fixed linear model to 0.080 h/Mpc with paired catalogue draws.
