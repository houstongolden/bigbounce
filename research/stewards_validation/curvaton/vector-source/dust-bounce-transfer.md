# Absolute entropy amplitude through an effective dust bounce

For a canonical, massless test curvaton on the effective dust metric below, the normalized contracting vacuum gives a post-bounce superhorizon field RMS per logarithmic wavenumber of **1/(6 t_B)**. With the [continuous-decay derivative](pivot-matching.md), an undamped entropy mode supplying all the scalar power requires **ρ_c = 3.8233 × 10⁻¹³ m_Pl⁴**, where m_Pl = G⁻¹ᐟ² is the unreduced Planck mass. This absolute-amplitude condition supplements the existing calculation of *relative* spectator and tensor transfer. [BigBounce row 15 and 15b](https://github.com/houstongolden/bigbounce/blob/13ee4a99ed254544d4a3de51124e141c61f0a7c6/project-context/NEXT_SCIENCE_LEDGER.md)

## Specified dynamics and normalization

Use a(t) = a_B[1+(t/t_B)²]¹ᐟ³, where t_B² = 4 M²/(3ρ_c) and M = (8πG)⁻¹ᐟ². This solves the dust continuity equation and the effective Friedmann equation H² = ρ(1−ρ/ρ_c)/(3M²). Only the homogeneous background is imported. Specify the spectator action separately as the minimally coupled free scalar action on this metric. A constant nonzero background σ̄ = 0.02 M with zero momentum supplies no stress or first-order metric source in this massless phase. Its linear perturbation is invariant under a linear time-slicing shift. A spatially homogeneous mass onset and an ensuing oscillation slice with negligible independent phase perturbation are additional assumptions for using the later decay derivative. [Wilson-Ewing, Eqs. 2–6](https://arxiv.org/pdf/1211.6269#page=2) · [Matter-bounce spectator mechanism](https://arxiv.org/abs/1101.0822)

With comoving k and the Fourier measure d³k/(2π)³, the dust positive-frequency mode is u = exp(−ikη)(1−i/kη)/(a√(2k)). In the far contracting dust solution η ≃ −3t_B |t/t_B|¹ᐟ³/a_B and aη ≃ 3t. In the overlap t_B ≪ |t| and k|η| ≪ 1, the leading term is u ≃ −i/(3√2 k³ᐟ² t). Its canonical momentum approaches Π = a³ u̇ = i a_B³/(3√2 k³ᐟ² t_B²). The exact zero-gradient equation conserves Π through H=0. Matching the growing incoming mode fixes the additive constant in

    u(t) = Π (t_B/a_B³) [π/2 + arctan(t/t_B)] .

The incoming constant vacuum contribution is subleading as k→0. On the expanding superhorizon plateau, |u| → π/(3√2 k³ᐟ² t_B), hence √[k³|u|²/(2π²)] = 1/(6t_B). The arbitrary a_B cancels. The plateau limit takes k→0 before arbitrarily late times; any finite k eventually re-enters in expanding dust. The constant homogeneous spectator itself has Π=0 and does not receive this growing-mode amplification.

## Consequence for the existing decay branch

Let G be the net linear transfer from the expanding plateau to δσ on the chosen oscillation slice. With s=σ/M, N_s=20.42481 and A_s=2.09890×10⁻⁹, single-source matching requires

    |G|/(6 M t_B) = √A_s / |N_s| = 2.24305 × 10⁻⁶ .

Thus M t_B / |G| = 74,303.73; equivalently |G|²ρ_c/M⁴ = 2.4150 × 10⁻¹⁰. For a fraction F of the scalar power with uncorrelated other sources the right side of this density relation scales by F, hence it gives an upper bound for F ≤ 1. For correlated sources a covariance calculation is needed. Setting G=1 is conditional on long-wavelength conservation through reheating and mass onset. Pure dust predicts a scale-invariant limiting spectrum and supplies no measured red tilt.

The [BigBounce summary](https://github.com/houstongolden/bigbounce/blob/13ee4a99ed254544d4a3de51124e141c61f0a7c6/arxiv/paper1_unified.tex#L1443) quotes a critical density range including 0.41 m_Pl⁴. At that illustrative endpoint the test equation formally gives √Δ²σ = 2.323 M per log k, versus a 0.02 M homogeneous field. Keeping the same N_s would require |G| = 9.657 × 10⁻⁷. The linear δN expansion about that background is already uncontrolled for the undamped input. This mismatch tests the specified massless metric prescription and conversion history. It cannot exclude other curvatons, prescribe a damping mechanism, or serve as a large-amplitude curvature prediction. Changing the bounce perturbation action, initial state, mass history or δN derivative changes the test. The mapping of an observed pivot to k t_B/a_B, the radiation transition, tensors, shear and full coupled backreaction remain unspecified.

## Independent checks

The [script](dust_bounce_transfer.py) integrates the finite-k complex Klein–Gordon equation from asymptotic dust data with y=asinh(t/t_B). In this coordinate g=3√2 k³ᐟ² t_B u obeys gᵧᵧ + tanh(y) gᵧ + (kt_B/a_B)² cosh(y)²ᐟ³ g=0. The integral of 1/(1+t²) independently reproduces π. At t/t_B=1000 the analytic zero-mode amplitude is 0.999682 of the plateau. The finite-k amplitude divided by that same-time zero-mode answer rises from 0.923916 at kt_B/a_B=0.03 to 0.999992 at 0.0003. Increasing the initial |t| tenfold or tightening the integrator tolerance tenfold changes amplitudes by less than 1.3 × 10⁻¹¹. The computed Wronskian obeys a³(u u̇*−u* u̇)=i to relative error below 2.3 × 10⁻¹¹. Run `python dust_bounce_transfer.py` with NumPy and SciPy to reproduce the [numerical receipt](dust-bounce-transfer.json).
