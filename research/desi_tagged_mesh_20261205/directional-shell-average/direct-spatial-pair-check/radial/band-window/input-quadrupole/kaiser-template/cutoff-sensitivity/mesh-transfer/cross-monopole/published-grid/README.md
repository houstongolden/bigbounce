# Published-grid geometry on the DESI development cross-monopole

[Protocol](kaiser-observable-protocol.md) · [Result](observable-geometry-result.md) ·
[Raw paired batches](observable-geometry.json) · [Original monopole experiment](../README.md)

![The old and published-width bins yield different cross-monopole mixing](desi-observable-geometry.png)

The sparse evaluator keeps only the modes in three selected output
shells. For each tracer and each interlacing phase, it evaluates the
three assignment nodes per coordinate and multiplies their Fourier sums.
It then forms the real cross-product, applies each field's compensating
TSC window, and averages the modes with real-FFT multiplicities.
It can therefore operate at the published $1000^3$ grid geometry
without constructing an entire three-dimensional field.

The bin widths and box geometry come from [the DESI analysis methods](https://arxiv.org/html/2604.05213v1#S3).
This test uses the earlier public development mask and fixed cross-Kaiser
model. Its selected shell edges are defined in the protocol. The same
catalogue pairs reproduce the archived response then supply the paired
difference in the new geometry. The code checks the original Fourier
oracle and agrees with a separately painted native dense FFT in a
manufactured smaller box.

The published analysis uses different catalogs and random depth. The
paper also applies radial and angular integral-constraint corrections
and a joint covariance. The paper links a generic Zenodo upload page.
Exact-title and arXiv-ID searches in the public Zenodo API returned
zero results at the audit. The standard DR1 full-shape release documents
different data products. This audit establishes a missing package
discovery, not that the underlying products cannot exist.
[Data availability](https://arxiv.org/html/2604.05213v1#S6) ·
[Standard DR1 clustering release](https://data.desi.lbl.gov/doc/releases/dr1/vac/full-shape-bao-clustering/)

For numerical replay use the checksum-bound source inputs and environment
in the [Pro launcher](run-observable-geometry.sh). For independent
reduction run the verifier with the raw result and parent raw monopole
archive.

[Velocity damping](velocity-damping/README.md) tests the published
tracer-specific damping factors on the same development mask.
