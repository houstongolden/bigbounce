# The longitudinal constraints fix the finite bounce flux

At bounce wavenumber k/a_B = one unreduced Planck mass, two independent integrations give all twenty entries of the five adiabatic transfer matrices within 2.60×10⁻¹¹. The constraint solution carries the metric and scalar field continuously through the bounce. For the width 0.2 history its endpoint matrix in the original (R,Π) basis is [[0.902964982, 0.155100431], [−0.613213833, 1.002132185]]. [All matrices and tolerance checks](results.json) · [Independent curvature integration](https://github.com/houstongolden/bigbounce/tree/27276faa/research/stewards_validation/curvaton/scalar-continuation)

## Constraint reduction

Use longitudinal gauge with equal metric potentials Ψ and canonical field χ=φ/M, where M is the reduced Planck mass. Primes denote derivatives in τ=a_B η/t_d. Set F=χ′, H=A′/A, s=δχ/F, A=a/a_B, and U=t_d²V/M², so F′+2HF+A²Uχ=0. Use the smooth canonical background, Ω=1−2 sech²y and Fourier Laplacian −κ². Equations (104) and (106), divided by their conformal units, give for nonzero Fourier modes

    Ψ′+HΨ = Ω F²s/2
    −Ωκ²Ψ−3HΨ′−(H′+2H²)Ψ = Ω[F(δχ)′+A²Uχ δχ]/2.

With δχ=Fs, the right bracket becomes F²(s′−2Hs). Substituting the first equation and H′−H²=−ΩF²/2 into the second yields s′=(1−2κ²/F²)Ψ−Hs. The cancellation of Ω holds on either open side of its zeros. Smooth longitudinal solutions extend there by continuity. F²=3p_d² A² h sech²y follows from φ̇²=ρh and t_d²ρ_c/M²=3p_d²; F never vanishes here. These two first-order equations are regular at H=0. Equation (125) together with (129) gives R=v/z=Ψ+Hs. Direct differentiation gives R′=−2Hκ²Ψ/F². Thus Z²=A²F²/(3H²) and Π=−2A²κ²Ψ/(3H). [Original constraints, pp. 15 and 17](https://arxiv.org/pdf/1111.3535#page=15)

## Bounce limit and a possible boundary source

For c=1+w_d, p_d=2/(3c), H=p_d A tanh(y)/cosh(y) and D=−κ²c coth(y), the exact subtraction gives

    T=Π−DR=κ²c coth(y) [(1−A cosh y)Ψ+Hs].
    T(0)=κ²c p_d s(0)=2κ²s(0)/3.

Here A(0)=1 and A_y(0)=0, so the first term in brackets is O(y²). R(0)=Ψ(0). An imposed jump ΔT=λR₀ at fixed R₀ requires Δs=3λR₀/(2κ²), Δδχ=F₀Δs, and ΔΨ′=−F₀²Δs/2. For λR₀≠0 this violates the source-free first-order evolution. Continuity of the metric potential alone would miss the discontinuity of the longitudinal scalar. A localized source or a different prescription would require a separate matching law. At exactly κ=0 the endpoint transformation has zero determinant and the spatial-gradient constraint (104) gives no homogeneous equation. This test cannot invert that mode or fix its independent homogeneous data.

## Numerical check and scope

Run `python verify.py` with NumPy, SciPy and the reference Git commit available. Unit columns are specified in (Ψ,s) at y=0, integrated outward through each smooth transition, and mapped to (R,Π) at y=±asinh(1). Elimination of the central basis gives the entry-to-exit matrix without any Laurent bridge. The upstream stiff onset finishes before entry for all five widths, so only the central enthalpy ramp enters the interval. The largest change on tightening the integration tolerance by 100 is 1.70×10⁻¹¹. These are finite-mode solutions of the specified effective single-field equations. Initial-state selection, a physical UV cutoff, evolution of a two-field entropy mode, and well-posedness for a continuum of modes in the Ω<0 interval remain separate questions.
