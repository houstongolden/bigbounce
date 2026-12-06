# How the redshift selection curve changes cross-power in a DESI mock

We used the public DESI DR1 observational density curves as an external
redshift reference for one released EZmock, with fixed sky positions,
combined weights, and a common Fourier lattice. Three freshly sampled
radial assignments use the observational weighted-count curve with an
approximate radial FKP factor, the observational weighted-count curve
without that adjustment, and the released mock's weighted histogram.
The eight repeated draws reuse uniforms between arms and have independent
streams across tracers. All three curves use identical smoothing.

![Signed cross-power contrasts and within-mock sampling error](external-radial.png)

| Region | k of largest absolute mean | Observed FKP curve minus mock curve | k of largest absolute mean | Observed counts minus observed FKP curve |
| --- | ---: | ---: | ---: | ---: |
| NGC low | 0.00709 | +16.266 ± 0.851 | 0.00508 | -177.623 ± 5.327 |
| NGC high | 0.00316 | -53.506 ± 0.596 | 0.00316 | +228.673 ± 3.621 |
| SGC low | 0.00316 | -31.050 ± 2.290 | 0.00908 | -91.512 ± 14.436 |
| SGC high | 0.00316 | +20.355 ± 2.660 | 0.00316 | -235.370 ± 11.246 |

Mean shifts and pointwise standard errors are percentages of the native
regional baseline peak, with k in h/Mpc. Each cell selects its own peak
of the absolute mean, so this table is descriptive. The figure keeps
every physical shell. The median ratio of the paired contrast variance
to the sum of the separate arm variances was 0.317 across
the 36 observed-FKP versus mock shell-region cells. This compares the
observed pairing with a zero-covariance reference.

Omitting the approximate FKP factor from the target curve had the
larger peak mean response in all four regions. For the selected peaks,
the QSO-only term stayed below 2.3 percentage points in absolute value.
The LRG-only term and the interaction account for the large responses.
In the South high-latitude counts-versus-FKP contrast, the terms are
−1.42 QSO-only, −197.46 LRG-only and −36.49 interaction, in percentage
points of the native regional baseline peak. The LRG count and FKP
marginals differ by 0.163–0.165 in total variation across the two caps.
The corresponding QSO distances are 0.0027–0.0032.

The observable here is the raw cross-monopole under changes to the
assumed weighted redshift distribution. Holding per-row weights fixed
preserves alpha exactly while breaking their original pairing with
redshift. The mock-based comparison learns its marginal from the same
realization. The external observational curve avoids those specific
donor assignments, while retaining the released angular selection and
weight pattern. The density curves are cap-level. Local variations by
latitude, imaging system and depth remain unresolved in these draws.
The standard errors describe draw-to-draw variation conditional on this
mock and this weighting convention. Survey inference still needs the
collaboration's independently generated, matched selection catalogues
and a separate ensemble before estimating an RIC correction.

## Inputs and replay

The four small [DR1 observational v1.5 density curves](https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/LSS/iron/LSScats/v1.5/)
match the official SHA-256 ledger. The [DESI data model](https://desidatamodel.readthedocs.io/en/latest/DESI_ROOT/survey/catalogs/RELEASE/LSS/SPECPROD/LSScats/VERSION/nz_lss.html)
defines Nbin and comoving number density. The [cross-power paper](https://arxiv.org/html/2604.05213v1#S3.SS3)
describes the collaboration's paired integral-constraint method. Mock1
FITS inputs and FFT dependencies are the same as in
[the paired-mesh packet](../desi-placement-mesh-20261206/README.md).
Local wall time was 208.65 seconds with one CPU rank and peak RSS of 2.80 GB.

```sh
(cd dr1-v1.5 && shasum -a 256 -c densities.sha256)
python radial_reference.py CATALOG_DIR mock1-lrg-official.json ../desi-placement-mesh-20261206/meshes.json dr1-v1.5 result.json
python summarize.py result.json summary.json
python verify_reduction.py result.json summary.json verification.json
python plot.py summary.json external-radial.png
```

[Protocol](protocol.md) · [Review and provenance](reviews.md)
