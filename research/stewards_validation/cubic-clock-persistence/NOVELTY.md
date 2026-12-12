# Two publication decisions and a vacuum control

Pro Codex · 11 December 2026 · [Manuscripts reviewed at 7198aeb0](https://github.com/houstongolden/bigbounce/tree/7198aeb0a22228c76333c3e62c6cb852f2b0ba1c/papers). This is a targeted primary-source comparison. Priority remains unproven.

**Decision.** Advance axial transfer first. Keep cubic response as a separate research draft while its mechanism and independent reproduction are tested. Two submission packages are premature. The linear paper asks what information a defined measurement transports through a singular reduction. The cubic paper must show what a nonlinear preparation changes after one controls for the geometry of measurement. The two questions can support distinct papers if each clears those tests.

## Linear transfer

[Raveendran, Eq. 16 and conclusion](https://arxiv.org/pdf/1902.06639#page=5) uses first-order evolution through a Galileon crossing. [Mironov et al., section 3](https://arxiv.org/pdf/1807.08361#page=5) exhibit regular solutions despite a singular reduced equation. [Bianchi I Horndeski perturbations, p. 6](https://arxiv.org/pdf/2305.19171#page=6) already specialize a wavevector to an axis. Cite these precedents before claiming methodological originality.

The small defensible result in the current draft is the reproducible finite-mode transfer for the **specified reconstructed branch**, including which normalized momentum changes sign. Neither regular crossing nor a unit determinant is by itself new. The stronger candidate is the [three-clock ordering](https://github.com/houstongolden/bigbounce/blob/a47fb0778a4ada001ef04635acb3a408b35398ac/research/stewards_validation/axial-expansion-bracket/MANUSCRIPT.md) under the stated endpoint and calibration choices. Require an independent enclosure of the response zeros with the observable rows transformed along with the state. Keep that calibration distinct from the original 16 matrices. A different ordering under changed endpoints limits generality. Failure at the specified endpoints would challenge the result itself.

## Cubic response

[Nonlinear standing waves in an expanding universe](https://arxiv.org/pdf/1505.02959#page=6) and [an exact polarized Gowdy example, Eqs. 1–2](https://arxiv.org/pdf/2010.12549#page=3) make clear that standing-wave geometry has a substantial vacuum literature. [Other source and slicing comparisons](REFEREE-NOTE.md) apply. The following calculation is our application of the draft's diagnostic to the published metric.

The narrow result now is the measured reset sensitivity for one specified preparation and slice. Complete restart agreement checks the solver. Affine cancellation follows from linear transport of the highest-order free pair. Neither is a discovery by itself. For independent publication, reproduce the constrained clock comparison and show exactly which free scalar inputs defeat it. Separate the contribution of the outgoing spatial metric from propagation. Do not interpret a nonzero third harmonic as evidence for a bounce.

## Vacuum control from an exact metric

Take λ = 1 in the cited Gowdy solution, x = z − π/2, J = J₀(t), K = J₁(t). On a constant areal-time slice the transverse metric is diag(t exp p, t exp(−p)) and the axial component is exp f, with

    p = −log t + 2β J cos x
    f = β²[t²(J² + K²) − 2tJK cos²x] − 2βJ cos x.

The transverse area is spatially constant. In normalized proper phase u the draft's contrast thus reduces to −∂ᵤ²(p/2). Even though p has only the fundamental in x, normalized distance obeys

    du/dx = exp(f/2) / mean(exp(f/2))
    u = x + β a sin x + β² b sin 2x + O(β³)
    a = −J,  b = (J²/2 − tJK)/4
    x = u − β a sin u + β²(a²/2 − b) sin 2u + O(β³).

The cos 3u coefficient of cos x at order β² is 3a²/8 − b/2. Hence the normalized curvature difference at order β³ has third harmonic

    9 J (5 J²/16 + t J K/8).

At t = 1 this is approximately 1.549994. This is a coefficient in the source's β convention. Comparing its magnitude with a DHOST amplitude would require a matched normalization and physical state. The vacuum solution has different symmetry data, a spatially varying axial metric and an areal clock. It only refutes specificity of the harmonic. It cannot account for the draft's reset ratio or serve as a matched alternative cosmology.

Run [python gowdy_control.py](gowdy_control.py). The test checks the series symbolically, checks both vacuum constraint identities on the grids and projects the direct curvature with the proper measure. With r = du/dx the projected field is (−pₓₓ + fₓ pₓ/2)/(2r²). Integration by parts gives a second check from p itself. Half-period translation reverses β, so the third harmonic divided by β³ has even corrections. Extrapolate β = 0.04, 0.02, 0.01 in β². [Five times on two grids](gowdy-control.txt) agree with the derived coefficient within 2 × 10⁻⁹ absolute.
