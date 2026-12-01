---
license: cc-by-4.0
language:
- en
pretty_name: DESI DR1 Anomaly-Score Candidate Catalogue
tags:
- astronomy
- DESI
- anomaly-detection
- spectroscopy
- catalogue
size_categories:
- n<1K
---

# DESI DR1 anomaly-score candidate catalogue (vAF.0.8)

A catalogue of 1,244 spectroscopically unusual science targets from DESI Data Release 1 (`iron`), selected by the reconstruction error of an archived convolutional autoencoder under a sealed, hash-bound run contract. **This is a candidate list for follow-up, not a discovery claim.**

## What is in the dataset

| File | Content |
|---|---|
| `flagship_sample_v2_enriched.parquet` | the 1,244-object candidate table (192 columns) |
| `flagship_sample_v2.parquet` | score and selection columns only |
| `flagship_crossmatch_v2_matched.parquet`, `flagship_crossmatch_v2_unmatched.parquet` | SIMBAD/NED 3.0 arcsec cone cross-match results |
| `flagship_wise_v2.parquet` | AllWISE W1, W2 and W1-W2 within 3.0 arcsec |
| `flagship_taxonomy_corrected.json` | descriptive taxonomy: 23 clusters, 9 families over the 675 objects with no SIMBAD/NED counterpart (spherical sky embedding, seed 42) |
| `family_evidence.csv`, `followup_targets.csv` | per-family evidence and 30 named follow-up targets in five tiers |
| `validation_contract_results.json` | 16 machine-checkable requirements: 11 PASS, 2 REPORTED, 1 STRUCTURED-BUT-WEAK, 2 FAIL by design |
| `recovery_benchmark.json` | known-object recovery benchmark (five reference classes) |
| `SHA256SUMS.txt`, manifests | checksums and generation manifests |

## How it was built

An autoencoder (SHA-256 `f5266ba4...5f07`) scores every science-target spectrum in DESI DR1: 28,425,963 raw rows, 27,547,223 unique `TARGETID`s, 21,793,550 passing the provenance gate (`OBJTYPE == TGT`, `COADD_FIBERSTATUS == 0`, `TARGETID > 0`). A pre-declared threshold rule yields 1,244 objects. The full chain (contract, weights, inference code, input catalogue and every output) is bound by the ten SHA-256 hashes in the paper's provenance table.

## Intended use

Follow-up observation planning, anomaly-detection method benchmarking, and studies of how autoencoder reconstruction error relates to instrument calibration.

## Photometry columns and the inverse-variance schema

The enriched candidate table (`flagship_sample_v2_enriched.parquet`, 1,244 rows, 177 columns) carries Legacy Survey DR10 fluxes `flux_g`, `flux_r`, `flux_z`, `flux_w1`, `flux_w2` (nanomaggies) and `ebv`, with no uncertainties. Inverse variances cannot be computed from the released tables: they are measurement outputs of the Legacy Survey tractor catalogues, not functions of the fluxes. The reserved columns for a later table version are `flux_ivar_g`, `flux_ivar_r`, `flux_ivar_z`, `flux_ivar_w1`, `flux_ivar_w2` (nanomaggy^-2), joined on `targetid` from the DR10 sweeps.

## Known limitations

- The score is almost entirely explained by the blue spectrograph arm's own reconstruction residual (94.9% of objects have it as worst-fit camera), evidence favouring a fixed-wavelength calibration origin over a spectral feature. It is uncorrelated with exposure quality and brightness (Spearman |rho| <= 0.10).
- The taxonomy is structured but not separated in the model's latent space; read it as a stratification of the candidate list, not as physical classes.
- The known-object recovery benchmark recovers none of five reference classes at its pre-declared bar, and has little statistical power for rare classes (95% upper limits up to 12.5% recovery).
- The released schema carries Legacy Survey `FLUX_*` columns but no inverse variances (`FLUX_IVAR_*`), so photometric dropout candidates can be refuted but not confirmed from the released tables alone. One photometric-join defect is disclosed in the paper.
- No selection function (completeness or purity) exists for this model and data pair; do not use the list for population statistics.

## Reproducibility

Stage A (scan, enrichment, cross-match, taxonomy): one rented GPU pod, 7 h 42 m 53 s, about $1.31. Stage B (regenerating every table, figure and number in the paper from the released files): under a minute on a laptop, no GPU, no network. See `REPRODUCIBILITY_MANIFEST.md` in the Zenodo record and the project repository.

## License and attribution

CC BY 4.0. Derived from DESI Data Release 1 (public), the DESI Legacy Imaging Surveys, AllWISE, SIMBAD (CDS) and NED (NASA/IPAC): please cite DESI DR1 and acknowledge those services.

## Citation

Golden, H. A provenance-sealed DESI DR1 anomaly-score candidate catalogue: selection, validation, and a null known-object recovery benchmark. Zenodo, DOI: TODO-DOI (none exists yet; fill after the Zenodo record is published).
