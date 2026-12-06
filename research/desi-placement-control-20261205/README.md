# Random radial placement changes DESI mock cross-power

Within public DESI DR1 dark EZmock FFA mock 1, reassigning the released
random redshift–weight tuples on the same sky positions changed the raw
LRG–QSO cross-monopole. The joint redshift and weight distribution was
preserved separately in each cap, latitude band, photometric system
and tile count for each tracer. Per-position random weights can change
because weight travels with its redshift. Released data were held fixed.

![Cross-monopole shifts after within-stratum radial tuple reassignment](placement.png)

| Receiving region | Largest binwise RMS | Largest tested shift | Largest interaction RMS |
| --- | ---: | ---: | ---: |
| North, low latitude | 2.99% | 4.82% | 0.40% |
| North, high latitude | 8.27% | 12.54% | 0.27% |
| South, low latitude | 8.27% | 13.66% | 0.76% |
| South, high latitude | 7.02% | 13.46% | 0.50% |

All values divide by the region's original peak absolute raw cross-monopole.
The RMS is over eight fixed-seed permutations. The maximum is over those
draws and nine bins. These are descriptive statistics from the
already-shuffled realization. The 13.66% maximum is in the South
low-latitude region at k = 0.011056 h/Mpc.

For the change in the cross product, the QSO increment times the baseline
LRG, the LRG increment times the baseline QSO, and the product of both
increments sum to the total. The implementation reproduces the native
unperturbed monopole within 6.80 × 10⁻¹² of each regional peak and
reproduces the direct joint shift from the three terms within
8.84 × 10⁻¹⁵. The change in this test is largely in the two
single-tracer terms. This raw, fixed-normalization comparison does not
estimate a new shot-noise subtraction or a likelihood systematic.

## Released randoms and a paired test

All 2,048 sampled leading rows across the four index-1 random FITS files
also match their named donor's redshift exactly. The download validated
the content ranges and recorded the four prefix digests. The full index-1
catalogues were not checked. The prior audit checked all 35,832,138 rows
in index 0. The release inventory lists 18 random files per tracer and
cap, with no explicitly unshuffled arm. [Index-0 donor audit](https://github.com/Hubify-Projects/bigbounce/tree/25706090fa5306d76a674db80311cfb8571b05e9/research/desi-random-lineage-20261205) · [Official mock1 inventory](https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1/dr1_survey_catalogs_dr1_mocks_EZmock_dark_v1_mock1.sha256sum)

The published radial integral constraint calibration compares paired
spectra with and without data-redshift shuffling across realizations.
The appropriate next comparison needs the same mock data and mask in
each arm, a data-independent random-redshift selection, matched FKP and
binning rules, and multiple assigned realizations. The present test
quantifies sensitivity to placement while retaining the release's
redshift selection. [Published paired method](https://arxiv.org/html/2604.05213v1#S3.SS3)

## Reproduction

Use the frozen [native estimator checkout](https://github.com/houstongolden/bigbounce/tree/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/cross-tracer-intake)
and its pinned pypower/MPI environment. Set `PYTHONPATH` to that
checkout's `cross-tracer-intake` directory. The two input JSON arguments
below come from that directory. Use the DESI release directory and
the official mock1 SHA-256 file listed above.

```sh
python placement.py CATALOG_DIR mock1-lrg-official.json lrg-qso-native-results.json placement.json
python reduce.py placement.json summary.json
python plot.py summary.json placement.png
python sample_index1.py CATALOG_DIR OFFICIAL_MOCK1_SHA256SUM index1-prefixes.json
```

[Study protocol](protocol.md) · [Paired draws](placement.json) · [Reduced values](summary.json) · [Index-1 range receipt](index1-prefixes.json)
