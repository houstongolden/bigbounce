# How local do redshift swaps need to be to change cross-power?

The public DESI dark v1 FFA mock 1 supplies the LRG and QSO data and assigned
index-0 randoms. We compare eight broad swaps of existing redshift–weight
tuples with the same permutations restricted to nested redshift intervals.
Every arm holds positions, the tuple multiset, both tracer normalizations,
the 96³ mesh, the nine physical Fourier shells and the estimator fixed.
The fine and coarse arms retain their own per-cell tuple multisets.

![Shellwise cross-monopole response for each assignment width](placement-width.png)

All RMS values are percentages of the original region's largest absolute
baseline cross-monopole among the nine shells.

| Region | Broad peak RMS | Δz 0.05 peak RMS | Δz 0.0125 peak RMS | 0.05 share at broad peak | 0.0125 share at broad peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| NGC low | 2.993% | 2.270% | 2.581% | 75.8% | 86.2% |
| NGC high | 8.268% | 6.896% | 4.370% | 83.4% | 52.9% |
| SGC low | 8.273% | 4.517% | 5.189% | 18.0% | 13.2% |
| SGC high | 7.016% | 4.018% | 3.571% | 21.6% | 17.9% |

The last two columns use the same shell in all three arms. Shells at which
each arm peaks may differ. Full shell vectors and the median of per-draw
displacement quantiles, separately for QSO and LRG, are in
[the numerical summary](summary.json). Displacement quantiles include
unmoved randoms. This measures one mock's sensitivity to relocating already
assigned donor tuples. The independently generated random arm and mock
ensemble are still required for survey radial-integral-constraint calibration
or inference on local primordial non-Gaussianity.

## Replay

Inputs were the eight checksum-pinned released files used by the archived
mesh run. The broad arm and normalized share statistic use that packet's
unchanged 96³ measurement. Its raw JSON has SHA-256
`65c47e7659e0b7bf98736e07ac1abc3bd018264bcbbe9b092f24a5a1af89e033`.
The reference native-estimator modules are the same sources as for
[the paired-mesh study](../desi-placement-mesh-20261206/README.md).
The full run took 192.56 seconds on one MacBook Pro CPU rank and peaked at
2.65 GB RSS. Runtime includes the input-binding validations and
uses zero GPU hours.

```sh
python restrict.py CATALOG_DIR mock1-lrg-official.json ../desi-placement-mesh-20261206/meshes.json shifts.json
python summarize.py shifts.json ../desi-placement-mesh-20261206/meshes.json summary.json
python verify_reduction.py shifts.json ../desi-placement-mesh-20261206/meshes.json summary.json verification.json
python plot_width.py summary.json placement-width.png
```

[Protocol](protocol.md) · [Review and provenance](reviews.md)
