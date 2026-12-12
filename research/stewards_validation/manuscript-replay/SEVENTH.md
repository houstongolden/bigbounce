# Does the exit cancellation survive the next order?

**Only if we allow another adjustment in these four tests.** The [earlier fit](FREE.md) used two free scalar data to match a curvature harmonic and its slope at the exit through fifth order. Holding those fitted data fixed, we find a nonzero seventh-order coefficient in every exit comparison. Two additional initial scalar coefficients can absorb it numerically at that one event. The two-time seventh-order residual depends on holding the initial sixth-order fourth harmonic fixed. [Releasing it](MODES.md) nearly cancels that coefficient at both times. The fifth-order mismatch survives.

These are new internal calculations in the same axial reduction. We evolved differences through seventh order, without a full nonlinear solver. There is no claimed error bound at finite amplitude. The calculation covers two selected phases and both lower-order prescriptions in the early-only study. It does not validate the full phase maps, the additional measurement time or the paper's separate restart construction.

## Frozen test

Use the two fourth-order prescriptions K and E at the same lower-order state. The difference in the normalized curvature pair begins at fifth order. Write its unscaled series as ε⁵D₅ + ε⁷D₇ + higher terms. Use the same frequency-scaled proper-time slope as in Section V. Fix the early fourth-order adjustment from [the original run](cancellation.txt) before computing D₇. In the first test set the initial differences of the sixth-order scalar pairs to zero. The fifth-order tensor fundamental and harmonic five also start with zero difference. Match the third-harmonic pair on the early slice through seventh order using the seventh-order tensor coordinate and momentum. All integrations then run forward without a reset.

| Phase | Second order | Exit-only fit, ‖D₇‖ | Joint fit, ‖D₅‖ | Joint fit, ‖D₇‖ | Joint balance amplitude |
| --- | --- | ---: | ---: | ---: | ---: |
| 2.3 | Kinetic | 2.6851e−5 | 7.2970e−8 | 2.4565e−5 | 0.05450 |
| 2.3 | Expansion | 1.0515e−5 | 1.4212e−8 | 1.1363e−5 | 0.03537 |
| 0.61288012 | Kinetic | 6.0329e−5 | 1.5721e−6 | 9.7168e−4 | 0.04022 |
| 0.61288012 | Expansion | 9.2712e−7 | 2.2822e−8 | 1.7440e−6 | 0.11439 |

Exit-only and joint columns refer to different frozen inputs. Joint norms stack the four components at field −0.020392528 and 0.093143159. The final column is √(‖D₅‖/‖D₇‖), where the two term lengths would agree. Terms need not be parallel. This is neither a convergence radius nor an observational amplitude.

![Relative change in the two-time residual fraction when including the seventh-order term](seventh.png)

The figure divides ‖D₅ + ε²D₇‖ for the joint fit by the same expression for the unadjusted comparison, then normalizes that ratio by its ε → 0 limit. For phase 0.61288012 with lower kinetic matching the fraction is 0.00431664 at the limit, 0.00432356 at ε = 0.01 and 0.02700 at ε = 0.1 in this two-term diagnostic. These values use two polynomials. They do not constitute independent finite-amplitude evolutions.

## How the difference calculation closes

The starting point is the reduced Routhian and canonical convention in [FOURTH.md](https://github.com/houstongolden/bigbounce/blob/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence/FOURTH.md). Both histories share the tensor through order three and the scalars through order two. The order-four homogeneous scalar difference is zero with common initial homogeneous data. Nonzero harmonics cannot source it linearly on a homogeneous background.

1. Evolve the common 14 variables. Propagate fourth-order scalar **differences** at harmonics two and four by the homogeneous response. Evolve the resulting fifth-order tensor differences at harmonics one, three and five. Retaining only harmonic three here would miss terms at seventh order.
2. For the sixth-order scalar source subtract the two equations. Cubic terms built entirely from common lower fields cancel. The surviving source is the directional derivative of the quadratic scalar forcing: shift its scalar slots by the fourth-order differences and its cubic tensor slots by the fifth-order differences. Take half the difference at shift parameters +1 and −1. This is exact for the quadratic source. Keep harmonics two and four. A sixth-order homogeneous or sixth-harmonic difference multiplied by the fundamental cannot generate harmonic three.
3. Expand the tensor velocity and flux through relative order σ³ for σ = ε². Include the lapse and volume terms, shift transport and mixed products of second and fourth orders. The cross coefficient from N + 2×10⁶ X³/N⁵ is 30(F−1) times the product of the two lapse coefficients. The code evolves the third harmonic with the seventh-order linear tensor pair included separately.
4. Project the normalized curvature −t″ − 2ζ′t′ in proper phase. For linear tensor A, common cubic fundamental a₁, common scalar Z at second order, fourth-order scalar differences W, sixth-order scalar differences U and fifth-order tensor differences b, the seventh-order third harmonic is

       9 d₃ + 2 A (U₂ − 2 U₄) + 2 a₁ (W₂ − 2 W₄) + 2 Z (b₁ − 5 b₅).

   Here d₃ is the seventh-order tensor difference at harmonic three. The slope follows by differentiating the products with the background proper-time derivative. The −5 factor comes from the difference frequency of modes two and five.

## Can a higher-order initial condition hide the mismatch?

Allow a sixth-order harmonic-two warp and momentum difference, leaving the fourth-order fit untouched. Rematch the initial tensor pair through seventh order. At this order the new pair acts through the same two-column transfer T as the lower-order scalar response. Its evolution is linear in this change and the tensor interaction is with the common fundamental. Compute T from the cubic solver, solve the least-squares problem for D₇ + T h₆, then evolve the adjusted data with the seventh-order equations.

At the exit all four adjusted seventh-order lengths fall below 10⁻¹¹. This is expected for two adjustable coordinates and a full-rank two-component response. For the joint fits the remaining seventh-order lengths in table order are 5.78e−8, 8.97e−9, 4.76e−6 and 2.63e−8. This minimizes the seventh coefficient alone. A finite-amplitude optimization of the complete series is a different calculation. No model for preparing the additional data has been established.

## Reproduction and scope

Use the [forward setup](FORWARD.md#replay). From this directory run

    for method in DOP853 Radau
    do
      if [ "$method" = Radau ]; then export DIFF_GRID=32; else export DIFF_GRID=16; fi
      python -B forward_data.py early-run/bigbounce-review early-run seventh "$method" > "early-run/$method.rows"
      python -B forward_data.py early-run/bigbounce-review early-run seventh "$method" retune > "early-run/$method.adjust"
    done
    cat early-run/{DOP853,Radau}.rows | cmp - seventh-results.txt
    cat early-run/{DOP853,Radau}.adjust | cmp - seventh-retune.txt
    python -B check_seventh.py

Byte comparisons assume the same toolchain. [Implementation](seventh.py) · [checks](check_seventh.py) · [figure](plot_seventh.py). [Event rows](seventh-results.txt) list method, grid size, phase, lower condition, fit, field and the two components each of D₅ and D₇. [Adjustment rows](seventh-retune.txt) give the first five labels, two new initial coefficients, seventh-order norm before and after adjustment and discrepancy from the transfer prediction.

The DOP853 path also evaluates the unexpanded Routhian variations, tensor velocity and flux on a complex circle in σ at each sampled state. It extracts Taylor coefficients by a 32-point average, a distinct algebra check. The first check mistakenly compared full tensor coefficients with forcing alone. Adding the linear fifth-order tensor terms to the comparison resolved the discrepancy without changing evolution. Both solver paths reuse the background, constraint response and conventions. Independent rederivation and a controlled remainder remain open.
