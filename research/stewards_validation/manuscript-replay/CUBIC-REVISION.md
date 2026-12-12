# Cubic review candidate · December 12

[Revised paper](cubic-exterior.pdf#page=5) · [Source package](cubic-exterior-source.tar.gz) · [Checksums](cubic-exterior.sha256) · [Builder](cubic_exterior.py) · [Frozen paper](cubic-review.pdf) · [Axial companion](AXIAL-REVISION.md)

## Decision for review

Section V.C asks how precisely the early data must be prepared on a modified exterior. The earlier matching argument establishes freedom in the initial state. The new calculation measures the effect of a specified error in that state. At the earlier start, coordinated errors of roughly 16 parts per million can cancel the reference signal. At the later start on the same modified geometry, that threshold is roughly 35.5%. The same error distribution has not been transported between starts.

[The full replay](BRIDGE-FULL.md) separates a matched linear wave from higher-order matching. [The sensitivity calculation](BRIDGE-SENSITIVITY.md) distinguishes the four-coordinate inverse condition number from errors in the one measured coefficient. This is a conditional statement about one reconstructed packet in a truncated system. A [higher-precision adjoint propagation](BRIDGE-ADJOINT.md) confirms the eight numerical gains on the same background. It does not independently certify the inverse map.

## Verification

Run `python -B cubic_exterior.py new-output-directory` with the TeX environment used for the axial candidate. The builder checks both original packets against the frozen manifest, patches the cubic source in memory, creates a separate archive and typesets two clean extractions. BibTeX reproduced the packaged bibliography. Both PDFs matched byte for byte. Nine pages, five figures and five tables were inspected. Earlier figure placement warnings were resolved by queuing the figures and verification table earlier. No overflows or unresolved references were reported. All 29 distinct PDF destinations returned HTTP 200. The archive contains typesetting inputs. Computation is linked separately.

This is a draft pending author review. Full external replication, novelty assessment, author and contribution confirmation, submission authorization and public identifiers remain open.

## Referee response

Claude Code Sonnet 5.5 recommended major revision in a text-only critique. The updated title and abstract identify a geometric harmonic on specified slices, foreground the preparation artifact and remove the tuned sensitivity threshold from the abstract. V.C retains the conditional calculation. The continuity and correction examples remain as tests of alternative preparations. The draft now identifies the selected phase's proximity to a denominator zero.

The [scan record](wave-scan.txt) distinguishes two tests. The example in the text uses ±10⁻⁵ radian offsets, while Table II uses the [finer check](ROBUSTNESS.md) at ±10⁻⁸. The 2.27 × 10⁻¹⁴ absolute discrepancy and 0.386% relative discrepancy are maxima at different restarts. Neither relative maximum can be assigned to the selected wave without checking its phase. The revised conclusion makes this separation explicit.

Section VI now compares the GR limit with a [standing wave](GOWDY-GR.md) and an [inhomogeneous scalar clock](GOWDY-CLOCK.md). The second test exercises the nonzero area term. Across both tests 1,968 sampled states include analytic initial values. A separate projection checks each curvature term at three slices. The GR controls do not traverse a bounce.

Section V.D holds the preparations fixed and [changes the exit surface](AREA-CLOCK.md). The compensated contrast moves from +0.241 ppm to −8.84% of the corresponding carried value. The abstract and conclusion now identify this dependence. Section VI reports an independent variation of the restricted axial action for the scalar pair. The derivation assumes the background equations and the axial restriction.

[Table V](CLOCK-GRAPH.md) extends the comparison to scalar kinetic density and scalar-flow expansion. The latter reverses the reset sign. Claude Code Sonnet 5.5 checked the proposed formulas in a text-only review and flagged local clock regularity, convention dependence and common numerical inputs. A separate graph calculation reconstructs all three displaced slices on the same histories. The measurement depends on which scalar is fixed. Prior work already treats the general issue of gauge and clock dependence.

[Figure 4](CLOCK-PHASE.md) compares the reset across two clocks at fixed early wave energy. The full 14-state evolution checks seven withheld phases. The abstract now distinguishes this phase fraction from the example for the compensated data.

[Figure 5](CLOCK-EPOCH.md) distinguishes equal expansion values on rising and falling branches. The abstract gives both fractions. A focused Sonnet 5.5 critique identified the clock pole and requested a finite-amplitude level-set test. The revision distinguishes a singular clock from a regular late zero and reports the limits of nonlinear sampling of the truncated fields.

Open review issues include the covariant reduction, independent replication of the new comparison, validity at finite amplitude, the assumptions of the modified ADM exterior and whether the correction examples should move to a supplement. No external referee decision has been received.

### Section V.B · page 5

The [individual exit calculation](ABSOLUTE-EXIT.md) and [uninterrupted replay](PHYSICAL-EXIT.md) replace the earlier pairwise example after Table III. The quadratic contrast changes sign when each history is matched to its own carried targets. The ordering of the truncated ratios holds across both interpolation segments for the recorded coefficients. Higher-order errors remain unbounded. The selected phase, amplitude convention and initial conditions limit the interpretation.
