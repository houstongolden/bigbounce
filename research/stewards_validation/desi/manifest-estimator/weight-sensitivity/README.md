# How often does estimated covariance change the fitted sign on released mock 1?

The fixed low- and high-latitude data and four survey windows came from one released DESI development mock. With the specified 72-dimensional Gaussian **population** covariance, the best-fit high-minus-low amplitude is **−2.388**. Using the original 384-vector synthetic training seed reproduces **−5.115**. The sign flips in **71 of 192** independent trials when each trial instead estimates that same covariance with 384 synthetic training vectors.

| Training vectors per covariance | Median contrast | Central 95% of fitted contrasts | Positive fits (of 192) | 95% binomial interval for positive fraction |
|---:|---:|---:|---:|---:|
| 192 | −1.79 | −29.96 to +89.34 | 92 (47.9%) | 40.7–55.2% |
| 384 | −2.29 | −18.15 to +68.62 | 71 (37.0%) | 30.1–44.2% |
| 768 | −2.95 | −13.15 to +9.11 | 57 (29.7%) | 23.3–36.7% |

Each trial refits both regional biases and amplitudes with the canonical nine-start estimator. All 576 fits passed its convergence and boundary checks. Only the independent covariance-training sample changes. The three sizes within a trial use nested rows. The intervals in the table quantify Monte Carlo error in the *sign frequency* under this synthetic training law. These numbers cannot establish a sky asymmetry or the probability of a positive physical contrast. The experiment shows why a single development-fit sign is weak evidence when the population contrast lies so close to zero. Independent catalog custody and realistic covariance training remain necessary for science inference.

[Prespecified experiment](protocol.md) · [All trial outputs and window hashes](results.json) · [Public development mock inputs](../mock1.manifest.json)

Run `experiment.py` with the existing fit-dev CAMB environment, one OpenMP thread and one BLAS thread. Only the released mock1 bandpowers and windows and deterministic synthetic draws are read.

**Testing the positive tail.** At training size 384, we selected the lowest, sixth-lowest, lower-middle, sixth-highest and highest fitted contrasts. Three independently seeded differential-evolution searches over the full four-parameter box, followed by local refinement using a separate coefficient implementation, recovered all five canonical minima to within $2\times10^{-11}$ in the objective and 0.000072 in the contrast. This includes the extreme values −21.24 and +107.54. The check supports the positive tail on these trials; a finite stochastic search does not certify globality for every trial. [Alternative optimizer](optimizer_check.py) · [Search results](optimizer-check.json)
