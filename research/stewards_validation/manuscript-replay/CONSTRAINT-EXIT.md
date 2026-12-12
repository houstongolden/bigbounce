# Nonlinear constraint check on fixed slices

For the [canonical extension](ABSOLUTE-EXIT.md), we reconstructed the lapse, shift and instantaneous velocities from the unexpanded axial constraints. Doubling ε from 0.1 to 0.2 at the contracting cut gives the following two-point orders, log₂(error at 0.2 / error at 0.1), after subtracting the homogeneous background constraint residual.

| Alternative | Scalar velocity modes 2,4 | Tensor velocity mode 3 | Lapse |
| --- | ---: | ---: | ---: |
| Kinetic | 7.9969 | 8.9956 | 5.9921 |
| Expansion | 7.9965 | 9.0000 | 5.9916 |
| First omitted power | 8 | 9 | 6 |

The comparison uses the retained coordinate and momentum polynomials as finite input, with missing coefficients set to zero. It tests the algebra on these slices. It does not evolve a nonlinear trajectory, test the [second extension](PHYSICAL-EXIT.md) or bound an accumulated exit error. The observed powers use two samples only. Several carried-state differences are at the numerical floor.

## Inverting the constraints

Use the [axial density](volume_four.py) per background volume. Let J = exp(w + 2Z) with w the homogeneous log-volume perturbation and Z the zero-mean warp. The axial log-scale perturbation e is homogeneous. Let A and B be the transverse and axial rate numerators including the shift contributions, with backgrounds P and L. U is the tensor momentum per background volume and T the tensor phase derivative, both including amplitude. Primes mean derivatives in axial phase.

Write M for the density derivative with respect to the warp velocity and R for its derivative with respect to the shift gradient. The shift equation and momentum definitions give

    R′ = −M Z′ − 2 U T
    M = J [−2(A+B)/N + 2b/(3N³)]
    R = J [2A/N − b/(3N³)].

The archived nonzero-mode scalar momentum pz has the linear background term removed. Continue that convention at finite amplitude by taking M = r₁ + 2(H₀pw + unit × pz + r₁Z), with r₁ = −2(P+L)+2b/3. The homogeneous log-volume and axial momenta are the means of M/2 and J(B−A)/N. Consequently the mean of R is **minus their sum**, or 2P − b/3 − H₀(pw+pe) with the stored dimensionless perturbations. An initial implementation used the wrong axial sign and failed the leading lapse test. The corrected code reconstructs both momenta and checks the shift equation independently after inversion.

Integrate the nonconstant modes of R by Fourier projection. At each phase solve the lapse equation with A and B expressed using M and R. For Y = X/N² the constraint divided by J is

    (A²+2AB)/N² − b(2A+B)/N⁴ − (1−g)Y − 15Y² − V
    − (1−10⁷Y³)q exp(−2e)(2Z″ + 3Z′² + T²) − U²/J² = 0.

The solver starts at N = 1 and checks the local derivative on each Newton step. The shift derivative is mean(B) − B. Take the zero-mean shift and project A − P + shift × Z′ and N U/J + shift × T onto the required harmonics. There is no division by the background expansion rate.

## Numerical controls

The supplied background has a small constraint residual. At the cut its magnitude divided by the lapse coefficient C is 2.26 × 10⁻¹¹. We solve once with that signed background residual removed to compare perturbations about N = 1, then again with the raw equation. At ε = 0.2 the kinetic lapse discrepancy changes from 9.62 × 10⁻¹² to 2.09 × 10⁻¹¹. The normalized third-mode velocity discrepancy changes from 7.2451 × 10⁻¹³ to 7.2445 × 10⁻¹³. The raw and adjusted solves must remain distinct in any future time integration.

[Code](constraint_exit.py) · [Output](constraint-exit.txt). Run `python quintic.py "$HOME/Code" constraint` with the [original dependencies](QUINTIC.md) and Git history. Each row gives slice, ε, adjusted residual magnitude divided by C, background residual magnitude divided by C, then the three discrepancies from the table for adjusted and raw solves respectively. Velocities are divided by the fixed Hubble unit. The lapse discrepancy is the maximum over phase relative to the polynomial through fourth order. C, K and E denote the cut. Bounce and exit use the carried history. The 64- and 128-point adjusted solves agree within 10⁻¹⁴ on the reported discrepancies. Both resolutions share the same perturbative inputs.
