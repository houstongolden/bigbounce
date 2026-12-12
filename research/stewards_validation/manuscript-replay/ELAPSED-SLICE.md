# What does a synchronized clock retain at the axial lapse zero?

The zero in [Section II.E](axial-readout.pdf#page=3) concerns the kinetic density on a uniform-field slice. **On an equal elapsed-time slice the kinetic density retains a momentum response.** Spatial curvature and kinetic density on that same displaced slice then determine the two axial scalar data in the prescribed linear model. The clock has to remember an earlier synchronization. This is an internal reconstruction, with no proposed detector or claim of observational feasibility.

## Comparing events

Use the manuscript's test clock. Synchronize elapsed time on the contracting uniform-field entry slice and define its scalar reading as t − tᵢ − T. Linearizing the unit timelike gradient with N = 1 + α gives Ṫ = −α and T(tᵢ) = 0. At fixed reading the coordinate time is displaced by **+T**. For X = y²/2 the resulting perturbation is

    δXτ = −2Xα + ẊT,        Ẋ = yẏ.

The clock carries the integral of the lapse from entry. This differs from choosing a uniform-X slice, where the displacement would be chosen to set δX to zero by definition. We neglect backreaction and work at first order.

For an axial mode the transverse spatial metric on the displaced slice is a⊥²[1+2(ζ+pT)] with p = H−s. Terms from the slope of the embedding times the shift are second order. The longitudinal metric perturbation cancels between the double divergence and Laplacian of the trace in the linear spatial Ricci scalar. A longitudinal relabeling leaves the transverse amplitude unchanged. Thus

    Zτ = ζ+pT,        δ³Rτ = 4q Zτ.

Both scalars refer to the same reading. The normalization δ³Rτ/(4q) requires a known nonzero physical squared wave number. Here and below quantities multiplying perturbations are evaluated on the background.

## Recovering two independent data

In the boundary-adjusted convention x = (ζ,u), α = a x with a = (−J,D)/C. Substitution of ξ and ζ̇ into the half-momentum equation, including the volume derivative, gives ẋ = Mx with

    M = [ Δ−DJ/C            D²/C          ]
        [ Fq−Δ²−J²/C       DJ/C−Δ−3H    ],
    J = Δ(D+Δ)+Gq,         Δ = 3s.

Write T = r x with r = (R,U). The regular propagator is invertible. Differentiation gives ṙ = −a − rM with r(tᵢ)=0. This transports the elapsed-time history into coordinates on the current state. In particular U is a coefficient of the current momentum, not the displacement of a fixed incoming vector.

At D = 0 choose q = −Δ²/G, so J = 0 and a vanishes for every state. Then

    [ Zτ  ]   [ 1+pR     pU  ] [ ζ ]
    [ δXτ ] = [ ẊR       ẊU  ] [ u ].

The determinant is ẊU. Equivalently T = δXτ/Ẋ, ζ = Zτ−pT and u = (T−Rζ)/U. For unnormalized spatial curvature the determinant is 4qẊU. The long-wavelength noise cost of [curvature reconstruction](LAPSE-RESPONSE.md) therefore remains. Changing synchronization changes r. Resetting the clock at the crossing sets r to zero there and destroys this inversion.

A short common average in elapsed time also keeps full rank locally. Express both rows on fixed initial data, integrate against a normalized shrinking kernel and use continuity of the determinant at zero width. This gives no quantitative exposure bound. The [earlier finite-window result](WINDOW-FIXED.md) instead averages perturbations on uniform-field slices. These are distinct operations.

## Numerical checks

[Directed interval guard](elapsed_guard.cpp) · [Build](elapsed_guard.sh) · [Output](elapsed-guard.txt) · [Backward propagation](elapsed_slice.py) · [Results](elapsed-slice.txt)

Run `bash elapsed_guard.sh elapsed-build` with the [MPFR dependencies](ANGLE-CERTIFICATE.md) in this directory. The interval program uses the [existing background integrator](../axial-expansion-bracket/mpfr_check.cpp) and the calibrated positive shear box. It propagates from entry through φ = 0.003. Opposite D endpoint signs and positive Ḋ on all tubes that can contain a root isolate one crossing in this interval. The [longer check](LAPSE-RESPONSE.md) covers the rest of the trajectory.

Graph slots 1–7 are H, y, s, q, R, U and the redshift ratio q(t)/qᵢ. The ratio starts at one and obeys the same homogeneous equation as q. Each candidate tube verifies G < 0 and bounds the required entry value −9s² divided by G times the redshift ratio, i.e. −9s²/(G × ratio). That value lies strictly inside the propagated entry band [9 × 10⁻¹², 2 × 10⁻¹⁰]. Thus the analytic joint zero belongs to the covered family. The code does not assume that all waves in the band cancel. It bounds U between 7.45 and 7.47 and ẊU between 0.14 and 0.36 throughout the candidate tubes for both corrections. Bounds were chosen after an exploratory run. The test is applied before Taylor remainder acceptance, so reported hulls may include extra candidate tubes.

Run `python -B elapsed_slice.py` with the [proper-time dependencies](PROPER-REPLAY.md). Two current unit columns evolve backward in curvature and canonical half-momentum. Subtracting their entry offsets implements synchronization without using the covector equation. DOP853 and Radau give U ≈ 7.46033 and ẊU ≈ 0.218097 for both tuned waves on the central trajectory. Resetting at the mean bounce instead gives U ≈ 0.00005298. The curvature coefficient R differs between models. Agreement of the displayed U digits does not establish equality.

A Claude Code Sonnet 5.5 text critique of the initial mixed-slice proposal identified the need to verify entry-band coverage and state indexing. The revised guard includes the independent redshift ratio and labels U explicitly. The same-slice transformation and revised code have not received external review. Two readings determine two unknowns conditional on the model and clock. They provide no redundant test of that model.
