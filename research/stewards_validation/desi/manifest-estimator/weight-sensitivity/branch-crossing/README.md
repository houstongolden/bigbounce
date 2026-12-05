# Covariance changes can switch the fitted minimum in DESI mock 1

Two preregistered positive-tail examples contain separate interior minima. On each path we held all 72 released bandpowers and the power model fixed and varied only the weight matrix through C(t) = (1−t) C_population + t C_sample.

![Two synthetic covariance paths where continued local minima cross](covariance-crossings.png)

| Training stream | Sample-covariance fraction at equal χ² | Contrast from population branch | Contrast from sample branch | Equal χ² |
|---:|---:|---:|---:|---:|
| 94 | 0.887222 | +9.274 | +69.077 | 91.0693 |
| 44 | 0.968689 | +2.806 | +105.241 | 87.0483 |

Each pair has positive local Hessian curvature and agrees in χ² within 10⁻¹¹. A separate derivative-free Powell calculation using the dense precision agreed on both minima at each crossing to within 0.000012 in the contrast. The objective gap in the lower panels subtracts the fit continued from the sample covariance from the fit continued from the population covariance. The population branch is already positive before each switch. Smooth motion therefore accounts for the sign transition along these paths, and switching minima accounts for the jump to the extreme positive values. The three other previously audited streams showed no resolved crossing and a maximum adjacent change no larger than 1.142.

The demonstrated crossings concern minima reached by continuation and nine starts on two selected synthetic covariance paths. They do not certify globality or prevalence. Report competing optima and objective gaps during blinded calibration, including on the covariance-trained data likelihood. Neither the switch probabilities nor the inferred latitude dependence in the sky follow from this example. The [DESI DR1 analysis](https://doi.org/10.1088/1475-7516/2025/06/029) uses a separate published analysis.

Pro Codex reproduced the JSON byte for byte. First-party Claude Code OAuth (claude-opus-5-5), given the protocol before seeing the results, independently checked what the interior curvature, objective ordering and multistart evidence can support. Run `python trace.py` in the established fit environment with one OpenMP and BLAS thread, and `python figure.py` in the figure environment. [Frozen protocol](protocol.md) · [Full continuation and refits](results.json)

## How often did competing minima appear in the frozen synthetic ensemble?

The same nine starts found a distinct, positive-curvature interior minimum in addition to the best fit in 159 of 192 draws. We counted alternatives whose fitted contrast differed from the best fit by at least one fNL unit. Retaining all 192 archived winning fits gives the following descriptive counts.

| Maximum objective gap Δχ² | Draws with a materially different fit | Draws with an opposite-sign fit |
|---:|---:|---:|
| 0.25 | 4 | 0 |
| 1 | 27 | 11 |
| 4 | 115 | 76 |

The existing analytic-whitening fit and the separate continuation implementation agreed on all candidate counts and objectives to a tolerance of 10⁻⁸. The draws vary covariance estimates for one fixed mock and one synthetic population. The thresholds describe objective gaps rather than calibrated confidence levels. [Frozen ensemble test](ensemble-protocol.md) · [Ensemble results](ensemble-results.json)

## Independent review of the calibration plan

On December 5 the Pro sent a methods-only prompt to the signed-in Grok Bot app, whose visible responder was You Bot (you.md). The app did not identify the underlying model. The reviewer distinguished changing the weights of fixed data from repeating the data-generating process and recommended tracking both local minima, reporting their objective gaps, and measuring coverage under known injected contrasts of either sign.

Use separate accounting for covariance-training replicates and independently generated data replicates. A close opposite-sign minimum at one weight is a diagnostic of ambiguity. A change of objective ordering across weights establishes a branch switch for those tracked minima. Coverage of a reported set requires its own prospective test. Sign stability is an output to report, not a condition for unblinding that can be selected after inspecting fits.

The signed-in Antigravity picker showed Gemini 4 Neon unavailable on the current plan and Gemini 4 Hydrogen Extra High at its quota limit until December 10, 2026, 5:47 p.m. Pacific. Antigravity did not contribute to this round.

## What changes when the data vary and the covariance is fixed?

We held the Gaussian population covariance fixed and reused the same 192 independent Gaussian perturbations at three injected contrasts. The frequency of a close opposite-sign minimum was 36–38 out of 192 trials across these injections, compared with 11 out of 192 when only synthetic covariance training varied on the fixed development mock. These counts concern different sources of variation. Their difference does not isolate a causal share of sky uncertainty.

| Injected contrast | Successful fits | Positive best fit | Correct sign, including failed fits in the denominator | Close opposite-sign minimum |
|---:|---:|---:|---:|---:|
| −40 | 189/192 | 63 | 126/192 | 38/192 |
| 0 | 191/192 | 100 | Undefined | 36/192 |
| +40 | 191/192 | 133 | 133/192 | 37/192 |

Five fits triggered the existing convergence, boundary or joint/null consistency checks. Three came from the same noise perturbation reused across injection settings. The failure reasons and trial IDs are retained. We did not replace them with outcomes from an altered search. This pointwise sign exercise does not define confidence-set coverage. [Preregistered setup](data-replicate-protocol.md) · [Realizations and failure IDs](data-replicate-results.json)

A post hoc derivative-free search audited the five failures using three independent starts for each unrestricted and zero-contrast fit. All five recovered tested minima with unrestricted loss at or below the null loss. Some search seeds still reached different objectives. For the shared perturbation at a true contrast of +40, the best tested unrestricted fit was −306.00 and the zero-contrast solution cost 1.61 more in χ². At the true contrast of −40, trial 41 gave a competing extreme best tested result of +984.26. The original preregistered failure counts above stand. Record these cases separately when designing independent optimizer checks or coverage calibration. [Post hoc search and candidate costs](data-replicate-failed-fit-audit.json)

## Paired response to reversing the injection

A separate exploratory check matches the three fitted contrasts by the reused Gaussian noise draw. Among 189 complete triplets, switching the physical injection from −40 to +40 shifted the fitted contrast by a median of **34.78** units against the injected change of 80. The interquartile interval was 17.48 to 60.45. The fit moved in the expected direction in 181 of 189 draws, yet the endpoint fits had the same sign in 117 draws and both signs were recovered in only 70. This distinguishes response to an injection from reliable recovery of the sign on a single realization. Three noise draws with one or more failed fits were excluded from the paired statistic. This audit uses the existing development simulations and does not authorize release of the held-out DESI catalogs. [Matched-noise calculation](paired-response.json)

## How much sign information does the development likelihood retain?

![Correct sign recovery for three decision rules at two injected contrasts](gaussian-sign.png)

A linear score that projects out the two local bias directions and the common amplitude recovered 149/192 signs at −40 and 153/192 at +40. The archived nonlinear fit recovered 126/192 and 133/192. Across paired noise draws, the projected score recovered more endpoint signs in 60 draws, fewer in 18 and the same number in 114. Failed nonlinear fits remain in the denominator, with three at −40 and one at +40. At zero injection the projected score gave 88 positive and 104 negative decisions, with no true sign to recover.

The optimal decision between the two exact injected means recovered 155/192 and 163/192 signs. Its Mahalanobis separation of 1.88824 gives an exact 82.74% success probability in this two-hypothesis Gaussian problem. The independent dense quadratic-loss calculation agreed with all whitened log odds within 2.13 × 10⁻¹³. The actual projected means predict endpoint success probabilities of 78.44% and 76.65%. The asymmetry follows from using the zero-injection mean as the fixed threshold for a nonlinear signal model.

This comparison shows that the archived sign decisions leave recoverable information under these fixed synthetic conditions. Both linear rules know the population covariance and the comparison point. The exact-means rule also knows both endpoint models in full. The projected score removes first-order nuisance effects only at its fixed expansion point. The observed gain does not establish a better likelihood under realistic parameter shifts, window mismatch, fitted covariance or independent sky data. It does not isolate the contribution of competing minima. A prospective stress test should vary both regional biases and the common amplitude, then evaluate the frozen score on separate simulated draws.

Pro Codex regenerated the archived draws, verified the four window hashes, checked both likelihood-ratio expressions and reproduced the JSON byte for byte. First-party Claude Code OAuth with claude-opus-5-5 reviewed the formula without the measured outcomes. It confirmed the sign convention and projection, and highlighted the nonlinear endpoint asymmetry and shared-noise dependence. No reserved DESI mock was opened. Chaussidon et al. uses a separate published power-spectrum pipeline, and Brown et al. provides an independent configuration-space analysis. [Frozen comparison rules](gaussian-sign-protocol.md) · [Numerical receipt](gaussian-sign-results.json) · [Power-spectrum analysis](https://arxiv.org/abs/2411.17623) · [Configuration-space analysis](https://arxiv.org/abs/2606.24651)

Run `gaussian_sign.py` from the fit-dev environment with one OpenMP and BLAS thread. Plot the committed receipt with `plot_gaussian_sign.py` in the figure environment.

## The sign advantage fails when tracer bias and common amplitude move

![Exact sign accuracy and null directional balance over a fixed 27-cell nuisance grid](gaussian-sign-stress.png)

The frozen local score met the stress gate in **11 of 27** settings. At zero regional contrast its modeled positive-decision probability ranged from **0.129% to 99.627%**. In the worst +40 injection, with both biases 0.4 above the reference and common amplitude −40, the exact probability of a correct sign was **0.628%**. The separate paired-run comparison agreed in direction. The projected score recovered **0/64** positive signs in that cell and the nonlinear fit recovered **57/64**.

The local score still led on the fresh nominal comparison, recovering 104/128 endpoint signs versus 83/128 for the archived fitting method run on those same draws. Over the nominal cell and eight corners together, the order reversed to 612/1,152 for the fixed score versus 682/1,152 for the nonlinear fit, including 146 failed nonlinear fits in its denominator. This aggregate assigns equal weight to a deliberately constructed set of cells. Treat it as a diagnostic, with no population or sky-frequency interpretation. In all 81 cell/injection combinations, the 8,192-draw check agreed with the exact Gaussian probabilities to within 0.639 percentage points. An alternate raw-space dot product and independently evaluated regional polynomial reproduced the exact score means within 3.56 × 10⁻¹⁵. [Fixed stress protocol](gaussian-sign-stress-protocol.md) · [Observations and failures](gaussian-sign-stress-results.json)

### Exact null invariance would remove contrast sensitivity

For each region r the model has fixed vectors T₀ through T₅ with coefficients b², f b(b−P), f²(b−P)², b, f(b−P), and 1. For a fixed linear score, let c₀ through c₅ be its dot products with those region-specific vectors. To make the expected score constant at common f throughout an open set of two independently varying biases and f, the coefficient of each region's b² must vanish for every f. That coefficient is c₀+c₁ f+c₂ f², so all three terms vanish. The coefficient of b then becomes c₃+c₄ f, forcing both terms to vanish as well. Only constant terms remain, even when the two regional amplitudes differ. This is an exact statement for this mean model. With the fixed Gaussian covariance, exact equality of null score distributions also requires equality of their means.

The whitened null differences on the 27-cell polynomial grid had rank ten, equal to the rank of all variable signal columns. The two subspaces matched to 1.91 × 10⁻¹³ in operator norm. At the evaluated endpoints, at most 4.37 × 10⁻¹⁵ of the whitened signal norm lay outside that null span. The algebra establishes the invariance result, while the rank check verifies it for these windows. The implication for this design is to retain a joint nuisance-aware likelihood or test data-adaptive or approximately invariant scores using independent calibrations. The result does not rule out those approaches. [Numerical span check](null-span-results.json)

Pro Codex ran the calculation locally. First-party Claude Code OAuth with claude-opus-5-5 independently confirmed the exact polynomial argument and the distinction between invariance and useful approximate scores. No reserved mocks or live data entered the run. Run `gaussian_sign_stress.py` and `null_span.py` in the same fit-dev environment, and `plot_gaussian_sign_stress.py` in the figure environment.

## Calibrating the adaptive score exposes a failure mode

We fit both regional biases and a common amplitude separately under the null for each synthetic data vector. We then projected the contrast derivative away from the fitted nuisance directions and measured its alignment with the residual. A finite-difference loss check agreed with the derivative, and the 10-dimensional representation reproduced scores from the full 72-dimensional observation space. On the original fresh evaluation draws, the unthresholded adaptive score returned 2,186 correct, 1,182 wrong and 88 withheld endpoint decisions. The frozen score returned 2,118 correct and 1,338 wrong on the same 3,456 endpoints. These are descriptive development counts from shared noise across settings.

The first predeclared cutoff treated failed training fits as upper-tail events. Three null cells had at least three such failures each, so the all-cell cutoff was infinite. It withheld every evaluation decision. The nominal-cell rank cutoff still made 93 calls across 1,728 null evaluations under all settings, with up to 8/64 in a cell. That cutoff is calibrated for the nominal model alone. [Original protocol](adaptive-sign-protocol.md) · [Original receipt](adaptive-sign-results.json)

![Null and endpoint call rates under three thresholds](adaptive-sign-nocall.png)

In a fresh run, assigning failed fits zero evidence in both samples restored a finite all-cell cutoff of **2.642**. The rule made **5/1,728 calls at zero contrast** and at most **1/64** in any evaluated null cell. Across the nonzero endpoints it called **209 signs correctly**, **27 incorrectly**, and made **3,220 no calls**, out of 3,456. Correct and incorrect calls were 85 and 24 at −40, and 124 and 3 at +40. The nominal-cell cutoff on those same fresh draws made 53 null calls and returned 465 correct and 80 incorrect endpoint signs. Shared draws across cells and amplitudes make these pooled counts descriptive.

On either protocol's exact null grid, the all-cell rank construction bounds the probability of any call by 3/65 for a new exchangeable datum, averaged over calibration and evaluation. The second protocol gets this bound by calibrating the same nonnegative evidence rule used for decisions, including zero evidence on fit failure. The observed counts do not prove continuous-nuisance coverage. The 27 wrong calls at nonzero injections illustrate why a point-null bound does not answer a wrong-sign question. For that, test the two composite directional nulls, with sign errors and withheld decisions recorded separately. [Fresh protocol](adaptive-sign-nocall-protocol.md) · [All cells and outcomes](adaptive-sign-nocall-results.json) · [Dufour's finite-sample Monte Carlo framework](https://jeanmariedufour.research.mcgill.ca/Dufour_2006_JE_MCT.pdf)

Pro Codex ran the simulations on CPU. First-party Claude Code OAuth (claude-opus-5-5) independently checked the rank proof, including shared draws, ties and fit failures, before seeing the results. The original run reproduced byte for byte. The fresh run checked the full versus reduced score and finite-difference likelihood gradient. Neither run opened reserved mocks or used paid compute. Run `adaptive_sign.py` in the existing fit-dev environment with one BLAS thread for the original receipt, and add `--calibrate-no-call` for the fresh receipt. Run `plot_adaptive_sign.py` in the figure environment.

## Nearby null models cap directional power

[Sensitivity under a reusable directional cutoff](reusable-sign.md) extends the calibration to zero and opposite-sign cases and measures the cost of a joint guarantee for frozen thresholds.

![Upper bounds on correct directional calls for either sign at 5% directional size](directional-information.png)

The low detection rates can arise from the geometry of the modeled bandpowers. A sufficiently nearby zero-contrast or opposite-sign model limits the power of every test that controls the probability of a wrong-direction call there. For two Gaussian means with the same known covariance, the Neyman–Pearson bound is Φ(Φ⁻¹(0.05)+d), with d the Mahalanobis distance. These are pointwise upper bounds. A feasible witness suffices even if the optimizer misses a closer one.

| True contrast at nominal nuisance values | Any test with size controlled on the named finite grid | Any test also controlling at a closer feasible null | Fixed affine threshold controlling the finite grid |
|---:|---:|---:|---:|
| −40 | 25.01% | 19.17% | 9.06% |
| +40 | 25.96% | 16.38% | 8.71% |

The closest named models at the two nominal endpoints had zero contrast and the nominal nuisance settings. Moving the biases and common amplitude within the stated box found closer zero-contrast witnesses. Their distances were 0.7733 and 0.6660. At the two weakest endpoints from that search, both true biases were shifted by −0.4 and the true common amplitude was −40. The all-test power bounds there were **7.09%** at contrast −40 and **7.22%** at +40. These are weak cells in the fixed synthetic model, with no population weighting.

For a fixed affine threshold, a null constraint extends to any convex combination of the named null **means** because the score has constant variance and a linear mean. The closest point in that convex hull yields the restricted upper bound. A Gaussian at this mean is generally outside the named null and cannot constrain arbitrary nonlinear tests. The constructed separating affine rule's power agreed with its upper bound to within 4.02 × 10⁻⁷ probability across the 54 endpoint problems. Each constructed rule was allowed to know its alternative mean, so the bound applies even to this endpoint-specific choice of affine direction. [Convex testing method](https://arxiv.org/abs/1311.6765) · [Fixed protocol](directional-information-protocol.md) · [Witness coordinates and certificates](directional-information-results.json)

Pro Codex reproduced the result file byte for byte. An independent regional polynomial and dense covariance solve checked the witness distances, and first-party Claude Code OAuth (claude-opus-5-5) checked both arguments before seeing the measured results. The bounds concern the released mock-1 windows with a stipulated Gaussian covariance. They do not measure DESI survey power or establish coverage over a continuous nuisance range. No reserved catalogs were opened. Run `directional_information.py` in the fit-dev environment with one BLAS thread and `plot_directional_information.py` in the figure environment.

## Which new measurements would change the sign-power limit?

![Directional power limits with hypothetical nuisance and contrast readouts](measurement-budget.png)

Even perfect knowledge of the two tracer biases and common amplitude leaves a nearby same-nuisance null. At the nominal −40 and +40 injections, this bounds power at **25.01%** and **25.96%**, respectively, for a test with 5% one-sided size. At the weakest tested nuisance setting, the same bounds are **7.46%** and **7.60%**. Giving the model tight independent readouts of the two biases and common amplitude, with standard deviations 0.05, 0.05 and 5, produces nominal bounds of 24.47% and 25.38% and nearly exhausts the gain available from those nuisance measurements in this experiment.

Adding a hypothetical independent readout of the regional contrast itself with standard deviation 20 moves the nominal upper bounds to **71.59%** and **72.02%**. The corresponding weakest-corner values are 64.25% and 64.29%. To permit 80% nominal power, the closest same-nuisance pair requires an independent contrast standard deviation of **17.47 or better for −40** and **17.57 or better for +40**, given the current bandpowers. The weakest corner requires about **16.14** for either sign. If using only the same bandpower observable, the pair instead requires at least seven total independent observations with this covariance at nominal settings. At the weak corner, the analogous counts are 151 and 138. These are necessary pairwise requirements. They do not guarantee a test with that power across the composite null. Independent synthetic observations model extra survey information. Resampling or adding simulation mocks cannot create such observational replicates.

The perfect-nuisance check enumerated the stationary points and endpoints of the exact quartic distance. For the other scenarios, a feasible null witness gives an upper bound even if closer witnesses exist. Independent dense covariance calculations reproduced the bandpower distance; independent auxiliary measurements contribute squared standardized differences in addition to it. The result and the plotted values reproduced on the Pro. [Frozen design](measurement-budget-protocol.md) · [Readout assumptions, witness coordinates, and bounds](measurement-budget-results.json)

A real multi-tracer or lensing measurement will generally share modes with the current bandpowers. If the current and new means differ by dx and da between a target and a null witness, and their joint covariance has blocks C, K and A, the increase in squared distance is the squared Mahalanobis norm of da−KᵀC⁻¹dx under conditional covariance A−KᵀC⁻¹K. Use paired development simulations to estimate those blocks and response differences before claiming a real gain. DESI tracer cross-correlations and quasar–CMB-lensing analyses are examples of additional observables, with their own response and covariance models. [DESI tracer cross-correlations](https://arxiv.org/abs/2604.05213) · [Quasar–CMB-lensing analysis](https://arxiv.org/abs/2305.07650)

Run `measurement_budget.py` in the existing fit-dev environment with one OpenMP and BLAS thread and `plot_measurement_budget.py` in the figure environment. No reserved mocks were opened.
