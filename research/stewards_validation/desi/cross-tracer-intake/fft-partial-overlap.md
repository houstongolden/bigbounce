# The cross-spectrum shot-noise term with partial random overlap

![Cross-spectrum monopole error before and after correcting for the shared randoms](fft-partial-overlap.png)

In the public DESI mock-1 northern low-latitude QSO split, we retained
2,238,370 random objects in each field. The partial-overlap case shared
1,119,185 of them, with different weights in the two fields. The matched
object products predicted **1,958.53** of raw shot-noise numerator per
ordered cross spectrum, independently checked by painting the merged
parent field. Leaving out both cross terms shifted the reconstructed
monopole by **1.206% of the peak parent raw monopole**. After correction the
maximum residual was **9.60 × 10⁻¹³** of that peak. With disjoint randoms,
the predicted cross shot-noise numerator was zero and the error was at
roundoff without a correction. The two ordered multipoles closed to
**9.42 × 10⁻¹²** of their corresponding peak parent magnitudes or better
across the two tests.

| Constructed case | Coincident random objects | Cross term per order | Raw parent noise fraction omitted | Monopole error after correction |
| --- | ---: | ---: | ---: | ---: |
| Partial, unequal weights | 1,119,185 | 1,958.53 | 2.283% | 9.60 × 10⁻¹³ |
| Disjoint | 0 | 0 | 0% | 1.20 × 10⁻¹² |

For disjoint data catalogs and random catalogs identified at the same 3D
positions, the cross noise of each order is
`α_A α_B Σ_shared w_A w_B`. The correction uses products of the two weights,
even when they differ. The parent comparison holds at the raw numerator
level. Each individual spectrum has its own window normalization. The
published pypower API permits raw numerator access, which the test uses
before subtracting any shot noise. [Estimator API](https://pypower.readthedocs.io/en/latest/api/api.html)

## What a matched-catalog intake must verify

The existing QSO random files contain distinct native integer IDs on
all 11,612,435 NGC rows and 6,513,850 SGC rows. Casting them to binary64
collapses them to only 4,199,641 and 2,442,488 distinct values,
respectively. Keep IDs as 64-bit integers or decimal strings throughout
export and transfer. On the same files, `TARGETID_DATA` has only 779,021
and 855,402 distinct values. The random identifiers lose precision in a
JavaScript Number or an untyped numeric CSV reader.

Confirm the parent random release, mock realization and random index for
each file. Join on lossless signed integer random `TARGETID` in the
documented identity namespace. Verify the actual Cartesian positions,
including redshift under the common distance convention. Neither the
assigned data target nor an angular match alone identifies an identical
3D random point. A common angular parent with different assigned
redshifts would yield distinct-position pairs and calls for a separate
finite-separation test. The control rejects duplicate identifiers,
non-integer keys and reused identifiers with different coordinates.
[DESI random catalog schema](https://desidatamodel.readthedocs.io/en/latest/DESI_ROOT/survey/catalogs/RELEASE/LSS/SPECPROD/LSScats/VERSIONpip/random_clustering_pip.html)

Grok Bot independently derived the weight product rule and recommended
recording the release, mock realization, random seed and full coordinates
before matching IDs. Its response also proposed a normalization identity.
The measured check uses the native parent’s own raw spectrum and reports
individual normalizations, with no assumed identity between them.

Codex ran this on the Pro, single MPI rank and one CPU thread, in
88.35 seconds with 14.91 GiB peak resident memory. All spectral outputs
matched the first run exactly. No LRG or reserved realization
was opened. No RunPod credits were needed. A measured LRG–QSO response and
its covariance require the paired data and random files. The construction
here validates estimator bookkeeping using two subsets of the same QSO
catalog.

Reproduce with `fft_partial_overlap.py CATALOG_DIRECTORY` using the same
pypower environment, MPI library and BLAS thread setting as the original
[FFT control](fft-closure.md). The runner checks the public manifest and
input digests before reading the FITS tables.

[Protocol](fft-partial-overlap-protocol.md) · [Numerical receipt](fft-partial-overlap-results.json) · [Evaluator](fft_partial_overlap.py) · [Figure source](plot_fft_partial_overlap.py)
