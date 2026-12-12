# Finite-amplitude evolution from the contracting cut

The unexpanded axial equations preserve the opposite changes in the two ratios in three sampled runs. A small mismatch in the incoming measurement accounts for most of the initial discrepancy with the [seventh-order calculation](ABSOLUTE-EXIT.md) at ε = 0.2. Rematching the incoming pair reduces the largest ratio discrepancy there from about 4.0 × 10⁻⁵ to 1.0 × 10⁻⁶.

| ε | Kinetic ratio | Expansion ratio | Largest absolute difference from seventh-order ratios |
| --- | ---: | ---: | ---: |
| 0.05 | 2.08432232 | 2.08468074 | 2.03 × 10⁻⁷ |
| 0.10 | 2.08407443 | 2.08550913 | 2.06 × 10⁻⁸ |
| 0.20 | 2.08264056 | 2.08837885 | 9.97 × 10⁻⁷ |

The common cubic limit is about 2.08439509. These numbers use six even scalar and six odd tensor harmonics on 96 phase points, DOP853 relative tolerance 2 × 10⁻¹² and absolute tolerance 2 × 10⁻¹⁷. The small-amplitude discrepancy is nonmonotone. Do not infer a convergence order from these three points.

## Initial data and readout

Use the canonical sixth-order prescription, the selected phase and the same field events as in Section V.B. Evaluate the retained canonical series at the cut, initially zeroing any missing coefficients. This includes truncating the spatial mean at fourth order. Starting from each alternative, vary the third tensor coordinate and momentum in turn until its normalized incoming harmonic and scaled slope agree with the carried ones within 10⁻¹² absolute. This adjusts data beyond the original order. Evolve forward from that cut through the bounce without another reset. The histories here are separate Cauchy problems. This test does not reconstruct their nonlinear early states, impose all-order kinetic or expansion matching, or implement the [other sixth-order prescription](PHYSICAL-EXIT.md).

Project minus the second tensor derivative minus twice the product of warp and tensor derivatives onto cosine three. Evaluate its slope by the product rule using the unexpanded velocities. Normalize both components by ε³ and scale the slope as in the paper. Use the norm of each alternative minus carried divided by the carried norm.

## Rates

Use the [nonlinear lapse and shift inversion](CONSTRAINT-EXIT.md) on each slice. Let θ be the axial phase, prime denote ∂θ and dots denote background proper-time derivatives. Let R be the axial Routhian per background volume, M its derivative with respect to the transverse warp velocity and W the log-volume perturbation. Denote the tensor by h, its momentum per background volume by U, its gradient by T, and the shift by S. Put J = exp(W), Y = X/N² and Q = J N (1 + 2 × 10⁶ Y³) q exp(−2e). Then

    ḣ = NU/J + S T
    U̇ + 3H U = (Q T + S U)′
    Ṁ + 3H M = 2 R_W − (−S M − 6 Q Z′)′ + (−2 Q)″.

The mean momentum equations use the averages of R_W and the explicit axial-scale derivative at fixed W. Subtract the background force before evolving the perturbations. For a nonconstant warp mode, M/2 contains both the scaled canonical momentum and r₁Z. Differentiating the latter contributes the subtractions r₁ Ż and 2 R_W(background) Z to the momentum force. The momentum unit varies inversely with background volume. Its time derivative cancels the corresponding dilution term. Convert rates to field derivatives only after projection.

## Controls and limits

At ε = 0.2 the largest change from the six-mode reference was 1.99 × 10⁻⁸ with four modes and 9.28 × 10⁻⁹ with eight modes, changing grid sizes with the mode counts. Solving the raw lapse equation instead of subtracting the background residual changed the ratios by at most 2.03 × 10⁻⁸. RK45 at relative tolerance 2 × 10⁻¹¹ changed them by at most 4.71 × 10⁻⁹. Loosening the four-mode DOP853 tolerance by a factor of 100 changed them by 2.08 × 10⁻⁶. These differences are empirical checks, not upper bounds.

Without finite rematching the incoming normalized discrepancy reaches 7.99 × 10⁻¹⁰ and an exit ratio moves by 4.04 × 10⁻⁵. Conditioning on matched input matters. The fixed-slice momentum checks include the bounce, where cancellation limits precision in the scalar sector. The integrators share the same equations, canonical convention and background. This does not prove continuum convergence or observational relevance.

## Replay

With the [same dependencies](QUINTIC.md) and full Git history run `python quintic.py "$HOME/Code" nonlinear`. [Solver](nonlinear_exit.py) · [Output](nonlinear-exit.txt) · [Numerical checks](check_nonlinear.py). The first 15 rows report absolute instantaneous momentum-rate differences divided by H₀ for the two means, even modes two and four and odd modes one, three and five. Trajectory rows give history, function evaluations, maximum initial mismatch before and after adjustment, then normalized exit components. Ratio rows give mode count per sector, grid size, amplitude, relative tolerance, background subtraction, rematching, method and the two ratios. Run `python check_nonlinear.py` to recompute comparisons from the recorded exit components.
