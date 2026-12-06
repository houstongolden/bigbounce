# Released DESI mock 1 randoms already use redshifts from the data

All **35,832,138** index-0 FFA random rows checked in the public DESI DR1 dark EZmock1 have a named data donor, and each stored redshift equals that donor's redshift exactly. The deliberately wrong donor gave 111 exact matches. Treat these released LRG and QSO randoms as the data-matched arm of a radial integral constraint test. A paired test requires the same realization with independently assigned random redshifts. [DESI DR1 mock release](https://data.desi.lbl.gov/doc/releases/dr1/#lss-mock-catalogs) · [Published paired-shuffle method](https://arxiv.org/html/2604.05213v1#S3.SS3)

Within 0.8 < z < 1.1, donors often lie outside the receiving region. The table counts assignments, including repeated draws of the same donor.

| Tracer and receiving cap | Random rows | Donor in other cap | Donor across \|b\| = 40° | Exact donor FKP weight product |
| --- | ---: | ---: | ---: | ---: |
| LRG North | 4,535,797 | 26.0% | 46.3% | 10.5% |
| LRG South | 2,553,991 | 62.9% | 43.9% | 0.0% |
| QSO North | 1,946,011 | 28.2% | 47.4% | 0.0% |
| QSO South | 1,087,935 | 53.2% | 37.7% | 10.9% |

![Donor-region shares of the released random FKP weight for LRG and QSO](donor-regions.png)

The figure apportions each receiving region's released `WEIGHT × WEIGHT_FKP` across four geographic donor regions. In the South QSO sample, high-latitude donors supply 73.3% of the receiving high-latitude weight and 62.4% of the receiving low-latitude weight. Their difference is 10.88 percentage points. The absolute differences in the other three combinations are at most 0.33 percentage points. These geographic regions are our analysis split.

As an arithmetic control, we increased each matched random row's published weight product by 0.1% when its donor is at high latitude, held the donor links fixed, and recomputed the total weights directly. The resulting finite differences recover the high-donor shares before FKP normalization. The exercise checks the matrix accounting for this explicit perturbation. Recovering the response of the power estimator requires a new measurement with matched catalogues and its own normalization.

## Reproduction

The [protocol](protocol.md), [row counts and matrices](lineage.json) and [independent row check](sample-verification.json) describe the public development-only test. The directory-level [official SHA-256 list](https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/EZmock/dark/v1/mock1/dr1_survey_catalogs_dr1_mocks_EZmock_dark_v1_mock1.sha256sum) authenticates all eight inputs. Donor identities in the random files are binary64 columns. The reader checks every stored value for finiteness, integrality and the exact integer range before joining.

Run `python audit.py CATALOG_DIR OFFICIAL_MOCK1_SHA256SUM lineage.json` with NumPy and Astropy. Run `python verify_sample.py CATALOG_DIR lineage.json` to replay 1,028 rows using Python integer keys and direct FITS lookups. Run `python plot.py lineage.json donor-regions.png` with Matplotlib. NumPy and Astropy ran on the Pro CPU. All catalogue access stayed within the already exposed mock1 files.

The published correction uses paired spectra with and without redshift shuffling. This census measures input provenance and regional mixing for one realization and one random index. It supplies neither a correction to the cross-power nor an uncertainty on the fitted primordial non-Gaussianity. [DESI auto-tracer calibration](https://arxiv.org/html/2411.17623v2#S4.SS4)
