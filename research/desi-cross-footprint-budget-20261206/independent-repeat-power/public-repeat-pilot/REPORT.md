# Four fresh public DESI repeats put the assumed correlation in question

All four preregistered South high-latitude banks completed on public EZmock 1. They added 320 distinct draw identifiers. The two prefix means in shell 9 had an observed challenger/reference SD ratio of **0.815** and a correlation of **−0.069** across the four fresh banks. The earlier crossed-moment planning model projected **0.960** and **0.827**, respectively. Four pairs give a noisy empirical estimate. The gap identifies paired prefix correlation as a quantity to measure directly before committing to a large campaign.

![Left, separate and shared variance estimates in each fresh bank. Right, the four paired means centered within each allocation.](south-shell-nine-pilot.png)

The separate-prefix SD ratio ranged from **0.881 to 1.006** in shell 9. The shared fit from 32/32 ranged from **0.924 to 0.961**, and the shared fit from the full bank ranged from **0.923 to 0.978**. All fitted variances were positive in all nine shells. More stable fits in these four banks do not establish their prediction error. At the 1.05 boundary the two fresh-bank test statistics were 0.363 for the Gaussian correlation test and 0.604 for studentized covariance. The pilot had no acceptance test.

Pooling the seven design-era banks with the four fresh banks gives an exploratory correlation of **0.633**. Omitting a single bank put that pooled correlation between 0.396 and 0.750. One fresh bank accounts for half of the four-bank sum of absolute centered-product deviations. At the original planning SD ratio 0.96006, plugging 0.633 into the Gaussian power calculator as a sensitivity scenario raises the shell 9 count from 615 to **1,159** pairs. At zero correlation it rises to **1,930**. These are scenario comparisons with the same marginal power target. They are not revised sample-size recommendations.

The four banks took 482.6 elapsed seconds total on one CPU rank on the Pro. Median elapsed time was **120.77 seconds** per South bank, of which **100.89 seconds** was inside the paint loops. Historical South paint loops had a 100.53-second median. The current pilot measured South only. Its total includes local catalogue validation, selection, painting and reduction. Independent-catalogue I/O, North throughput and multi-rank efficiency remain unmeasured in this pilot.

All eight public input files were hash-bound to the painter manifests. The four output digests matched, the baseline residual was zero and the largest normalized closure error was 1.09 × 10⁻¹⁴. A Node implementation independently checked all 72 prefix means and the 11 leave-one-out calculations from the raw banks. The two independent reductions also agreed on the fresh and pooled statistics. Claude Code Sonnet 5.5 through first-party OAuth checked the covariance algebra and the limits of pooling.

The 32/32 reference remains in force. The pilot measured conditional painting variability on the same public mock. Coverage under the real repeat distribution and transfer to distinct mocks remain open, and the Air reserve stayed sealed. No GPU or RunPod capacity was used.

[Protocol](PROTOCOL.md) · [Results](result.json) · [Runtime and replay](RUNTIME.md) · [Independent review](METHOD-REVIEW.md)
