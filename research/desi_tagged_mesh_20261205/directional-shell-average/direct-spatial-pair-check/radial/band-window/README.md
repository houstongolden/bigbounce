# Finite input bands on one released DESI mock mask

[Protocol](band-protocol.md) · [Result](band-result.md) · [Raw batches and covariance](band-profile.json)

![The finite-band DESI window and adjacent-band sign test](desi-band-profile.png)

For an isotropic input shell ([a,b]) with uniform Fourier-volume
weight, the normalized pair kernel is the mean of (j_0(kr))
over (k^2,dk):

[
G(r;a,b)=\frac{3}{r^3(b^3-a^3)}
  [\sin(kr)-kr\cos(kr)]_{a}^{b},
\qquad G(0;a,b)=1.
]

Each band is normalized by its volume, so the input has the
same integrated variance before survey weighting regardless of
width. In the convention (d^3k/(2\pi)^3), recovering the
finite-band integral for constant spectral density (P=1)
requires multiplying by ((b^3-a^3)/(6\pi^2)).
This scaling is positive and leaves signs unchanged.

The implementation uses midpoint and halfwidth identities and
a short even-power expansion to avoid unstable subtraction.
It uses physical separations without periodic wrapping for
the sinc. Cell assignment and Fourier-bin summation remain on
the periodic two-subgrid estimator. Its four control means come
from the same frozen mask, endpoint weights and normalization.
A disjoint pilot fixes the coefficients before validation.

## Reproduce

Use [the parent environment and pinned catalogue](../../README.md).
Run from this directory. Add the two ancestor directories to
`PYTHONPATH` so `direct_pairs.py`, `radial_baseline.py`, and
`radial_profile.py` are importable. The archived four-radius
order-17 control receipts in `..` are pinned by SHA-256.

```bash
anchor=../../../spherical-angle-check/angular96.json
"$PYTHON" band_profile.py "$VERIFIED_MOCK1" "$anchor" .. band-profile.json
"$PYTHON" verify_bands.py band-profile.json
"$PYTHON" plot_bands.py band-profile.json desi-band-profile.png
```

The independent method checks were Codex/Astra and the signed-in
Pro Grok Bot science-review conversation. Grok Bot does not disclose
the serving model. Both derived or confirmed the normalized
kernel and emphasized equality between the sampled control's
expectation and its deterministic reference. Grok Bot identified
independent forward injection-recovery and actual survey mask
and weight parity as requirements for a likelihood application.

[Paired 96 and 128 mesh comparison](paired-grid/README.md)
checks both adjacent bands, the wider pair of bands, and three output bins.

[Full-mask forward injection](forward-repaint/README.md)
checks both registered bands without the sampled-pair lookup.

[Input quadrupole](input-quadrupole/README.md) adds a second input
multipole using a symmetric endpoint prescription on the two registered bands.
