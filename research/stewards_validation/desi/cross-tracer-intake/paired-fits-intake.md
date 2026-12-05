# A runnable intake check for the matched LRG and QSO catalogs

The new intake reader binds the four public QSO FITS files to their
recorded public development digests and checks the four accompanying LRG
files against a supplied manifest. It measures candidate coincidences
after the shared 0.8 < z < 1.1 selection and existing Galactic latitude
split. The output separates full 3D coincidences, shared sky positions
with different redshift, and raw ID matches with differing angles.
All checks use the FITS signed 64-bit TARGETID and the product of the
two native catalog weights.

On the actual released QSO catalogs compared with themselves, the reader
recovered **143,362 data rows and 3,033,946 random rows** across the four
regions. Every selected row matched its 3D coordinates and the independent
sum of squared weights. There were zero ID overlaps across the selected
latitudes and zero matches between data and random roles. These are
self-control outcomes. A separate locally fabricated peer-FITS test
produced one coincidence, one radial shift and one angular collision per
region and role. That test rejected a bad transfer digest and a mock
identifier outside the defined development scope.

At intake, confirm any inferred common random parent using release identity and
transfer lineage. Raw ID matches across role or latitude boundaries are
diagnostic. The candidate monopole numerator is the sum of the same-role
coincident data weight products and α₁α₂ times the coincident random
weight products, per order and before window normalization. Different
angular coordinates may reflect collisions or numerical precision. Either
needs provenance and precision review before using a coincidence term.
The reported finite radial monopole bound applies only to the tagged
same-angle shifted-redshift pairs. It still requires a quadrupole and
window assessment. [DESI random FITS schema](https://desidatamodel.readthedocs.io/en/latest/DESI_ROOT/survey/catalogs/RELEASE/LSS/SPECPROD/LSScats/VERSIONpip/random_clustering_pip.html)
· [Measured radial-pair control](radial-pairs.md)

## Run it

Place both caps' data and one index-0 random file per tracer in one local
catalog directory. Keep the independently verified transfer receipt with
the LRG manifest. The tool requires metadata fields `realization` =
`mock1`, `purpose` = `development`, and `caps` with `NGC` and `SGC`.
Each cap contains `tracer` and `random` objects with `path` and
`sha256`. For NGC, the LRG basenames are
`LRG_ffa_NGC_clustering.dat.fits` and
`LRG_ffa_NGC_0_clustering.ran.fits`. Use the corresponding SGC filenames
for the second cap. An accepted manifest binds the local bytes. Source
equivalence depends on the transfer verification.

```sh
python paired_fits_intake.py CATALOG_DIRECTORY --qso-self-control
python paired_fits_intake.py CATALOG_DIRECTORY --lrg-manifest VERIFIED_MOCK1_LRG.json
python test_paired_fits_intake.py QSO_CATALOG_DIRECTORY SCRATCH_DIRECTORY
```

The Pro ran both local checks on CPU. The sampled LRG origin range
request timed out with zero response bytes. No LRG or reserved file was
opened for this result. The named public development files still need
transfer before measurement on two real tracers. The self-control
receipt reproduced byte for byte.
[Transfer scope](README.md#transfer-scope-for-the-public-development-files)
· [Prespecified protocol](paired-intake-protocol.md)
· [Public QSO receipt](paired-fits-intake-results.json)
· [Synthetic peer-FITS receipt](paired-fits-fixture-results.json)
