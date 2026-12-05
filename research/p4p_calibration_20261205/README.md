# Released chirality catalog and Galaxy Zoo winding votes

This diagnostic compares the released P4 catalog used by P4′ with two Galaxy Zoo 1 reference samples. It measures agreement and rejection at the released catalog labels and cuts. The released checkpoint's original training membership was not retained. These samples have unknown overlap with training, and the diagnostic does not provide a physical dipole sensitivity or bound.

| Reference sample | Unique matches | Agreement among all released winding labels | Agreement among strict accepted winding labels | Strict excluded among reference CW | Strict excluded among reference ACW |
| --- | ---: | ---: | ---: | ---: | ---: |
| Standard votes | 48,399 | 91.16% (39,279 / 43,090) | 96.29% (31,976 / 33,208) | 30.71% (7,190 / 23,410) | 32.02% (8,001 / 24,989) |
| Consistent mirror votes | 8,147 | 96.20% (7,439 / 7,733) | 98.58% (6,677 / 6,773) | 16.73% (650 / 3,885) | 16.99% (724 / 4,262) |

Strict acceptance requires a released winding label, `primary_hc`, and a passing raw-flip quality flag. P4′ also applies a final pixel-support selection that is absent here. The higher agreement is accompanied by rejection of 31.39% of the matched standard-vote cohort and 16.87% of the matched mirror-vote cohort. The mirror cohort has stronger vote cuts and partly overlaps the standard cohort. After reversing the mirror winding convention, all 7,454 objects meeting both reference cuts have consistent reference labels. That is a convention check on overlapping human classifications.

The north-of-+32° and south-of-or-at-+32° results are descriptive declination splits. The strict accepted response in the standard-vote cohort is 0.916 north and 0.931 south. Coordinates are used for matching and this split. This split does not recreate the paper's imaging team or pixel selection, and the comparison does not adjust for differences in morphology, quality, or survey selection.

## How to interpret the response

Define reference imbalance in the matched sample as `t = P(reference CW) − P(reference ACW)`. Assign the released outcome `Z` as +1 for clockwise, −1 for anticlockwise, and 0 for unselected. Given fixed class-conditioned rates, write the expected signed output as `o + g*t`, and the acceptance rate as `a + b*t`. The slope at equal reference prevalence among retained galaxies is `g/a − o*b/a²`. The observed slopes are 0.926 in the standard cohort and 0.972 in the mirror-consistent cohort. The program verifies the analytic slopes with finite differences. These are properties of the matched reference populations under a specified reweighting. A sky-dependent physical transfer would additionally require independent truth labels, the exact released footprint and cuts, and propagation of selection and label uncertainty through the estimator.

The next experiment needs a blind, documented sample outside the original training membership, or independent data and a checkpoint trained from explicit membership if the original exclusion cannot be established. Preserve rotatable images, show randomly oriented and mirrored views independently, include hard-to-label and not-spiral cases, and retain refusals. Stratify by imaging team, morphology and signal-to-noise before inspecting the outcomes.

## Reproduce

1. Save the [immutable released Parquet](https://huggingface.co/datasets/bamfai/galaxy-chirality-catalog/resolve/db11023306ab4eed1d7727670bd78e127b7af17a/apjs-release/v1.0.244/p4_catalog_primary_safe_v1.0.244.parquet) as `catalog.parquet`. See its [release manifest](https://huggingface.co/datasets/bamfai/galaxy-chirality-catalog/resolve/db11023306ab4eed1d7727670bd78e127b7af17a/apjs-release/v1.0.244/MANIFEST.json) and the [checkpoint limitations](https://huggingface.co/bamfai/galaxy-chirality-v2/blob/237d021c451d75cf86a875e86d4de498b74e2f12/README.md#bias-and-limitations).
2. Save [Galaxy Zoo 1 Table 2](https://galaxy-zoo-1.s3.amazonaws.com/GalaxyZoo1_DR_table2.csv.gz) as `gz1-table2.csv.gz` and [Table 5](https://galaxy-zoo-1.s3.amazonaws.com/GalaxyZoo1_DR_table5.csv.gz) as `gz1-table5.csv.gz`. The [Galaxy Zoo 1 data release](https://data.galaxyzoo.org/) and [Lintott et al.](https://academic.oup.com/mnras/article/410/1/166/1032478) describe the tables and mirrored views.
3. With Python 3.11 or later and NumPy 2.5.5, pandas 3.1.2, PyArrow 22.0.0, and SciPy 1.18.1, run `python calibrate.py` beside the three inputs. The script verifies their SHA-256 checksums. The two CPU replays on the MacBook Pro produced byte-identical output. See the [protocol](protocol.md) and [complete counts and responses](calibration-pilot.json).

A targeted Claude Sonnet 5.5 review, run through first-party Claude Code OAuth on the Pro, reproduced the aggregate agreement, rejection fractions and local slope. That review saw the two aggregate tables. It did not inspect the cross-match or the reference images. We report descriptive differences and omit independent-object significance estimates because shared label and sky systematics were not evaluated.

See also the [rotation audit](../p4p_rotation_review_20261205), which established that repeat disagreement alone does not identify the released-view classification error.
